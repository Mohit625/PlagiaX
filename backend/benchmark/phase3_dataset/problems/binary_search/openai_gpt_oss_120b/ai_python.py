import collections

def _binary_iteration(arr, target, bounds):
    low, high = bounds
    if low > high:
        return -2, False
    mid = (low + high) // 2
    if arr[mid] == target:
        return mid, False
    if arr[mid] < target:
        bounds[0] = mid + 1
    else:
        bounds[1] = mid - 1
    return None, True

def binary_search_iter(arr, target):
    bounds = [0, len(arr) - 1]
    for _ in range(len(arr)):
        idx, cont = _binary_iteration(arr, target, bounds)
        if idx is not None and idx != -2:
            return idx
        if not cont:
            break
    return -1

def _process_target(arr, target):
    return binary_search_iter(arr, target) != -1

def main():
    arr = tuple(range(0, 200, 2))
    targets = collections.deque([4, 50, 198, 7, 101])
    found = 0
    while targets:
        if _process_target(arr, targets.popleft()):
            found += 1
    print(found)

if __name__ == "__main__":
    main()