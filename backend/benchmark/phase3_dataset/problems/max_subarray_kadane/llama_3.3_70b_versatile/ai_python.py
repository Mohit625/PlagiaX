from collections import deque

def input_handler(arr):
    return deque(arr)

def compute_max_subarray(arr):
    return max_subarray_helper(arr)

def max_subarray_helper(arr):
    max_queue = deque([arr[0]])
    best = arr[0]
    for x in arr[1:]:
        current = max(x, max_queue[-1] + x)
        max_queue.append(current)
        best = max(best, current)
    return best

def output_handler(result):
    print(result)

def main():
    data = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
    arr = input_handler(data)
    result = compute_max_subarray(arr)
    output_handler(result)

if __name__ == "__main__":
    main()