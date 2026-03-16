

def quick_sort():
    yield from _quick_sort(0, len(arr) - 1)
    colors[:] = [SORTED] * len(arr)

def _quick_sort(l, r):
    global comparisons, swaps