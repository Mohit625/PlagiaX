from collections import deque

def _process_merge_step(left, right):
    result = []
    i = 0
    j = 0
    len_left = len(left)
    len_right = len(right)
    while i < len_left and j < len_right:
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def _iterative_merge_sort(arr):
    if not arr:
        return []
    
    stack = deque()
    stack.append(arr)
    
    while stack:
        current = stack.pop()
        if len(current) <= 1:
            continue
        
        mid = len(current) // 2
        left_part = current[:mid]
        right_part = current[mid:]
        
        if len(left_part) > 1:
            stack.append(left_part)
        if len(right_part) > 1:
            stack.append(right_part)
            
    return _perform_merges(arr)

def _perform_merges(arr):
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left_result = _iterative_merge_sort(arr[:mid])
    right_result = _iterative_merge_sort(arr[mid:])
    
    return _process_merge_step(left_result, right_result)

def _format_output(sorted_list):
    return ",".join(str(x) for x in sorted_list)

def main():
    data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
    sorted_data = _iterative_merge_sort(data)
    print(_format_output(sorted_data))

if __name__ == "__main__":
    main()