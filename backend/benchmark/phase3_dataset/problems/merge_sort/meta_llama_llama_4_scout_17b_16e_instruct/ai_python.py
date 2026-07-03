from collections import deque

def split_list(input_list):
    mid = len(input_list) // 2
    return input_list[:mid], input_list[mid:]

def merge(left, right):
    result = []
    while left or right:
        if not left:
            result.extend(right)
            break
        if not right:
            result.extend(left)
            break
        if left[0] <= right[0]:
            result.append(left.pop(0))
        else:
            result.append(right.pop(0))
    return result

def iterative_sort(input_list):
    if len(input_list) <= 1:
        return input_list

    queue = deque([(input_list, [])])
    while queue:
        current, sorted_so_far = queue.popleft()
        if len(current) <= 1:
            sorted_so_far.extend(current)
            if queue:
                queue[0] = (queue[0][0], sorted_so_far)
            else:
                return sorted_so_far
        else:
            left, right = split_list(current)
            queue.append((left, []))
            queue.append((right, []))

def process_input(data):
    return iterative_sort(data)

def output_result(sorted_data):
    print(",".join(str(x) for x in sorted_data))

def main():
    data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
    sorted_data = process_input(data)
    output_result(sorted_data)

def helper_sort(data, sorted_so_far):
    if len(data) <= 1:
        sorted_so_far.extend(data)
        return sorted_so_far
    else:
        left, right = split_list(data)
        left_sorted = helper_sort(left, [])
        right_sorted = helper_sort(right, [])
        return merge(left_sorted, right_sorted)

def alternate_sort(data):
    return helper_sort(data, [])

def test_alternate_sort():
    data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
    sorted_data = alternate_sort(data)
    output_result(sorted_data)

if __name__ == "__main__":
    main()