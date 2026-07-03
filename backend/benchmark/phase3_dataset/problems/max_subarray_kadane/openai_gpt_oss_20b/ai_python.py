from collections import deque

def _process_element(x, current, best):
    current = max(x, current + x)
    best = max(best, current)
    return current, best

def _max_subarray_iter(arr):
    dq = deque(arr)
    first = dq.popleft()
    current = best = first
    while dq:
        x = dq.popleft()
        current, best = _process_element(x, current, best)
    return best

def main():
    data = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
    print(_max_subarray_iter(data))

if __name__ == "__main__":
    main()