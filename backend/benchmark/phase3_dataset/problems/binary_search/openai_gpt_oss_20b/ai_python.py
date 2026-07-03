from collections import deque

def binary_search_step(low, high, arr, target):
    mid = (low + high) // 2
    if arr[mid] > target:
        return low, mid - 1, None
    if arr[mid] < target:
        return mid + 1, high, None
    return low, high, mid

def binary_search_iter(arr, target):
    low, high = 0, len(arr) - 1
    for _ in iter(lambda: low <= high, False):
        low, high, result = binary_search_step(low, high, arr, target)
        if result is not None:
            return result
    return -1

def process_target(target, arr, found):
    if binary_search_iter(arr, target) != -1:
        return found + 1
    return found

def main():
    arr = deque(range(0, 200, 2))
    targets = deque([4, 50, 198, 7, 101])
    found = 0
    target_iter = iter(targets)
    while True:
        try:
            target = next(target_iter)
        except StopIteration:
            break
        found = process_target(target, arr, found)
    print(found)

if __name__ == "__main__":
    main()