from collections import deque

def merge(left, right):
    result = deque()
    i = j = 0
    total = len(left) + len(right)
    for _ in range(total):
        i, j, result, done = merge_step(i, j, left, right, result)
        if done:
            break
    return list(result)

def merge_step(i, j, left, right, result):
    if i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
        return i, j, result, False
    elif i < len(left):
        result.extend(left[i:])
        return len(left), j, result, True
    else:
        result.extend(right[j:])
        return i, len(right), result, True

def process_stack(stack, sorted_map):
    while stack:
        sub, processed = stack.pop()
        if not processed:
            if len(sub) <= 1:
                sorted_map[id(sub)] = sub
                continue
            mid = len(sub) // 2
            left = sub[:mid]
            right = sub[mid:]
            stack.append((sub, True))
            stack.append((right, False))
            stack.append((left, False))
            sorted_map[id(left)] = None
            sorted_map[id(right)] = None
        else:
            mid = len(sub) // 2
            left = sub[:mid]
            right = sub[mid:]
            sorted_left = sorted_map[id(left)]
            sorted_right = sorted_map[id(right)]
            sorted_map[id(sub)] = merge(sorted_left, sorted_right)

def merge_sort_iterative(arr):
    if len(arr) <= 1:
        return arr[:]
    stack = deque([(arr, False)])
    sorted_map = {}
    process_stack(stack, sorted_map)
    return sorted_map[id(arr)]

def main():
    data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
    sorted_data = merge_sort_iterative(data)
    print(",".join(map(str, sorted_data)))

if __name__ == "__main__":
    main()