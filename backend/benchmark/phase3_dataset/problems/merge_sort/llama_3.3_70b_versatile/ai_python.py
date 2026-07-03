from collections import deque

def split_array(arr):
    if len(arr) <= 1:
        return [arr]
    mid = len(arr) // 2
    return [arr[:mid], arr[mid:]]

def merge_arrays(arrays):
    result = deque()
    array_queue = deque(arrays)
    while len(array_queue) > 1:
        left = array_queue.popleft()
        right = array_queue.popleft()
        merged = merge(left, right)
        array_queue.append(merged)
    result.extend(array_queue[0])
    return result

def merge(left, right):
    result = deque()
    i, j = 0, 0
    while i < len(left) and j < len(right):
        if left[i] > right[j]:
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def sort_array(arr):
    arrays = split_array(arr)
    sorted_array = merge_arrays(arrays)
    return sorted_array

def print_array(arr):
    print(",".join(str(x) for x in arr))

def main():
    data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
    sorted_data = sort_array(data)
    print_array(sorted_data)

main()