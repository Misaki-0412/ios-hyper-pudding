#!/usr/bin/env python3
"""Host-only selector/firmware contract checks, not an EFI loader implementation."""
from dataclasses import dataclass
import re
from staging_gate import clean


@dataclass(frozen=True)
class Selector:
    name: str
    base: int
    width: int

    def __post_init__(self):
        if not re.fullmatch(r"[a-z0-9-]+", self.name):
            raise ValueError("invalid board name")
        if not (0 < self.base < 1 << 64 and 0 <= self.width < 1 << 32):
            raise ValueError("invalid selector")


def one(pattern, text, label):
    values = re.findall(pattern, text, re.M)
    if len(values) != 1:
        raise ValueError(f"missing or ambiguous {label}")
    return values[0]


def source_selector(text):
    text = clean(text)
    name = one(r'^\s*name\s*=\s*"([a-z0-9-]+)"\s*;', text, "name")
    body = one(r'\bloader\s*\{([^{}]*)\}\s*;', text, "loader section")
    base = int(one(r'\bfb-base\s*=\s*<(0x[0-9a-fA-F]+|[0-9]+)>\s*;', body, "fb-base"), 0)
    widths = re.findall(r'\bfb-width\s*=\s*<([0-9]+)>\s*;', body)
    if len(widths) > 1:
        raise ValueError("duplicate width")
    if "fb-width" in body and len(widths) != 1:
        raise ValueError("unparsed width")
    return Selector(name, base, int(widths[0]) if widths else 0)


def conflicts(selectors):
    if len({x.name for x in selectors}) != len(selectors):
        raise ValueError("duplicate board name")
    pairs = []
    for i, a in enumerate(selectors):
        for b in selectors[i+1:]:
            if a.base == b.base and (a.width == b.width or not a.width or not b.width):
                pairs.append(sorted((a.name, b.name)))
    return sorted(pairs)


def resolve_strict(selectors, base, width):
    """Diagnostic policy only: refuse absent evidence or any overlapping match."""
    conflicts(selectors)  # reject duplicate board names
    if not (0 < base < 1 << 64 and 0 < width < 1 << 32):
        return {"status": "invalid-observation", "selected": None}
    matches = sorted(x.name for x in selectors
                     if x.base == base and (not x.width or x.width == width))
    if len(matches) != 1:
        return {"status": "ambiguous" if matches else "unrecognized", "selected": None}
    return {"status": "unique-selector-only", "selected": matches[0]}


def candidate_contract(dsc, memory_map, simplefb, overlay, loader, primary_boards):
    dsc = "\n".join(l.split("#", 1)[0] for l in dsc.splitlines())
    if one(r'^\s*PLATFORM_NAME\s*=\s*(\w+)\s*$', dsc, "platform") != "pudding":
        raise ValueError("unexpected platform")
    dims = {name: int(one(rf'^\s*gSiliciumPkgTokenSpaceGuid\.PcdFrameBuffer{name}\|([0-9]+)\s*$',
                          dsc, name))
            for name in ("Width", "Height", "ColorDepth")}
    region = one(r'^\s*\{"Display Reserved",\s*(0x[0-9A-Fa-f]+),\s*(0x[0-9A-Fa-f]+),\s*AddMem,',
                 memory_map, "display region")
    base, length = (int(x, 16) for x in region)
    # Require the reviewed source chain, rather than treating a reserved map
    # range as proof of the runtime GOP base.
    provider = ('LocateMemoryRegionByName ("Display Reserved", &FrameBufferRegion)' in simplefb
                and '*BaseAddress = FrameBufferRegion.Address' in simplefb
                and '*Width      = FixedPcdGet32 (PcdFrameBufferWidth)' in simplefb
                and 'mFrameBuffer.Mode->FrameBufferBase = BaseAddress' in simplefb
                and 'mFrameBuffer.Mode->Info->HorizontalResolution = Width' in simplefb)
    if not provider or "SimpleFbDxe/SimpleFbDxe.inf" not in overlay:
        raise ValueError("source-only GOP derivation not established")
    if not all(s in loader for s in ("platforms[i]->fb_base != SCREEN.base",
                                     "platforms[i]->fb_width == SCREEN.width",
                                     "PLAT = &platform_qemu_virt")):
        raise ValueError("primary selector source changed")
    if not (0 < dims["Width"] < 1 << 32 and 0 < dims["Height"] < 1 << 32
            and dims["ColorDepth"] == 32 and 0 < length < 1 << 64
            and base + length <= 1 << 64):
        raise ValueError("invalid or unsupported candidate display declaration")
    required = dims["Width"] * dims["Height"] * (dims["ColorDepth"] // 8)
    existing = [source_selector(b) for b in primary_boards]
    hypothetical = Selector("pudding", base, dims["Width"])
    return {
        "candidate_source_only": True,
        "packed_display_fits_declared_region": required <= length,
        "existing_selector_conflicts": conflicts(existing),
        "with_candidate_selector_conflicts": conflicts(existing + [hypothetical]),
        "existing_table_diagnostic": resolve_strict(existing, base, dims["Width"]),
        "hypothetical_table_diagnostic": resolve_strict(existing + [hypothetical], base, dims["Width"]),
        "runtime_gop_verified": False, "independent_board_identity_verified": False,
        "activation_eligible": False,
    }
