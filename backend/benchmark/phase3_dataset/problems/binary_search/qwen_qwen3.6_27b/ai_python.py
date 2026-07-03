import collections

def compute_midpoint(low, high):
    return (low + high) // 2

def check_match(arr, mid, target):
    return arr[mid] == target

def adjust_bounds(arr, mid, target, low, high):
    if arr[mid] < target:
        return mid + 1, high
    else:
        return low, mid - 1

def search_iterative(arr, target):
    stack = [(0, len(arr) - 1)]
    while stack:
        low, high = stack.pop()
        if low > high:
            return -1
        mid = compute_midpoint(low, high)
        if check_match(arr, mid, target):
            return mid
        new_low, new_high = adjust_bounds(arr, mid, target, low, high)
        stack.append((new_low, new_high))
    return -1

def process_targets(arr, targets):
    count = 0
    for t in targets:
        result = search_iterative(arr, t)
        if result != -1:
            count += 1
    return count

def main():
    arr = list(range(0, 200, 2))
    targets = [4, 50, 198, 7, 101]
    found = process_targets(arr, targets)
    print(found)

if __name__ == "__main__":
    main()