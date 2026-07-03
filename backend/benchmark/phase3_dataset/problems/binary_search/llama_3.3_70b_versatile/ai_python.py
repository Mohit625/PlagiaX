from collections import deque

def handle_input(arr, targets):
    return deque(targets)

def search(arr, target):
    stack = [(0, len(arr) - 1)]
    while stack:
        low, high = stack.pop()
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            if mid + 1 <= high:
                stack.append((mid + 1, high))
        else:
            if low <= mid - 1:
                stack.append((low, mid - 1))
    return -1

def process_target(arr, target):
    return search(arr, target) != -1

def count_found(arr, targets):
    found = 0
    while targets:
        target = targets.popleft()
        if process_target(arr, target):
            found += 1
    return found

def main():
    arr = list(range(0, 200, 2))
    targets = handle_input(arr, [4, 50, 198, 7, 101])
    found = count_found(arr, targets)
    print(found)

main()