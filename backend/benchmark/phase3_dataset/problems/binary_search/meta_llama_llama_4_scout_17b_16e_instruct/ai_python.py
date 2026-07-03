from collections import deque

def search_helper(arr, low, high, target):
    stack = deque([(low, high)])
    while stack:
        low, high = stack.popleft()
        if low > high:
            continue
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            stack.append((mid + 1, high))
        else:
            stack.append((low, mid - 1))
    return -1

def compute_found(arr, targets):
    found = 0
    for target in targets:
        result = search_helper(arr, 0, len(arr) - 1, target)
        if result != -1:
            found += 1
    return found

def main():
    arr = list(range(0, 200, 2))
    targets = [4, 50, 198, 7, 101]
    found = compute_found(arr, targets)
    print(found)

if __name__ == "__main__":
    main()