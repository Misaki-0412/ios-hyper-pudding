#include "scanout_layout.h"
#include <stdint.h>

static bool multiply(size_t a, size_t b, size_t *out)
{
    if (a != 0 && b > SIZE_MAX / a)
        return false;
    *out = a * b;
    return true;
}

static bool add(size_t a, size_t b, size_t *out)
{
    if (b > SIZE_MAX - a)
        return false;
    *out = a + b;
    return true;
}

bool pudding_scanout_validate(const struct pudding_scanout_layout *l)
{
    size_t row_bytes, total;
    if (!l || !l->width || !l->height || !l->bytes_per_pixel)
        return false;
    return multiply(l->width, l->bytes_per_pixel, &row_bytes) &&
           row_bytes <= l->stride &&
           multiply(l->stride, l->height, &total) &&
           total <= l->buffer_bytes;
}

bool pudding_scanout_region(const struct pudding_scanout_layout *l,
                            size_t x, size_t y, size_t width, size_t height,
                            size_t *first_byte, size_t *end_byte)
{
    size_t row, col, start, last, end, span;
    if (!first_byte || !end_byte || first_byte == end_byte ||
        !pudding_scanout_validate(l) || !width || !height ||
        x >= l->width || y >= l->height ||
        width > l->width - x || height > l->height - y)
        return false;
    if (!multiply(y, l->stride, &row) ||
        !multiply(x, l->bytes_per_pixel, &col) ||
        !add(row, col, &start) ||
        !multiply(height - 1, l->stride, &last) ||
        !multiply(width, l->bytes_per_pixel, &span) ||
        !add(start, last, &end) || !add(end, span, &end) ||
        end > l->buffer_bytes)
        return false;
    /* The exclusive end includes any intervening stride padding; device-specific
       alignment, tiling, cache, DMA, fence and pixel-format checks are separate. */
    *first_byte = start;
    *end_byte = end;
    return true;
}
