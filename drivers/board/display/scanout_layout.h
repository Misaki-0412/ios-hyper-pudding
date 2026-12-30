#ifndef PUDDING_SCANOUT_LAYOUT_H
#define PUDDING_SCANOUT_LAYOUT_H

#include <stdbool.h>
#include <stddef.h>

/* Host-testable linear-buffer contract, not a DPU/DSI hardware driver.
 * All dimensions, strides, format sizes, and buffer limits come from caller
 * evidence. No defaults or device-specific addresses are assumed. */
struct pudding_scanout_layout {
    size_t width, height, bytes_per_pixel, stride, buffer_bytes;
};

bool pudding_scanout_validate(const struct pudding_scanout_layout *layout);
bool pudding_scanout_region(const struct pudding_scanout_layout *layout,
                            size_t x, size_t y, size_t width, size_t height,
                            size_t *first_byte, size_t *end_byte);

#endif
