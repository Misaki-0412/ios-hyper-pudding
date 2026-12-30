#include "scanout_layout.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    /* Synthetic dimensions; no hardware values. */
    struct pudding_scanout_layout l = {8, 3, 2, 20, 60};
    size_t start = 99, end = 99;
    assert(pudding_scanout_validate(&l));
    assert(pudding_scanout_region(&l, 1, 1, 3, 2, &start, &end));
    assert(start == 22 && end == 48);
    assert(pudding_scanout_region(&l, 0, 0, 8, 3, &start, &end));
    assert(start == 0 && end == 56);
    assert(!pudding_scanout_region(&l, 8, 0, 1, 1, &start, &end));
    assert(!pudding_scanout_region(&l, 7, 0, 2, 1, &start, &end));
    assert(!pudding_scanout_region(&l, 0, 2, 1, 2, &start, &end));
    assert(!pudding_scanout_region(&l, 0, 0, 0, 1, &start, &end));
    assert(!pudding_scanout_region(&l, 0, 0, 1, 1, NULL, &end));
    assert(!pudding_scanout_region(&l, 0, 0, 1, 1, &start, &start));
    assert(start == 0 && end == 56); /* rejected requests do not alter outputs */
    l.stride = 15;
    assert(!pudding_scanout_validate(&l));
    l.stride = 20;
    l.buffer_bytes = 59;
    assert(!pudding_scanout_validate(&l));
    l = (struct pudding_scanout_layout){SIZE_MAX, 2, 2, SIZE_MAX, SIZE_MAX};
    assert(!pudding_scanout_validate(&l));
    l = (struct pudding_scanout_layout){1, SIZE_MAX, 1, 2, SIZE_MAX};
    assert(!pudding_scanout_validate(&l));
    assert(!pudding_scanout_validate(NULL));
    puts("scanout layout synthetic checks passed");
    return 0;
}
