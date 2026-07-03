from collections import deque

def max_subarray_sum(arr):
    if not arr:
        return 0

    queue = deque([(arr[0], arr[0])])

    for x in arr[1:]:
        current_best, current_sum = queue[-1]
        new_sum = max(x, current_sum + x)
        new_best = max(current_best, new_sum)
        queue.append((new_best, new_sum))

    return queue[-1][0]


def compute_max_subarray(arr):
    return max_subarray_sum(arr)


def handle_input_output():
    data = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
    result = compute_max_subarray(data)
    print(result)


if __name__ == "__main__":
    handle_input_output()