import sys
from collections import deque

def _merge_step(left, right, i, j, out):
    if i < len(left) and j < len(right):
        if left[i] > right[j]:
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    return i, j, out

def _merge_lists(left, right):
    result = deque()
    i = j = 0
    for _ in iter(lambda: (i < len(left) and j < len(right)), False):
        i, j, result = _merge_step(left, right, i, j, result)
    result.extend(left[i:])
    result.extend(right[j:])
    return list(result)

def _iterative_merge_sort(arr):
    queue = deque([[x] for x in arr])
    while len(queue) > 1:
        left = queue.popleft()
        right = queue.popleft() if queue else []
        queue.append(_merge_lists(left, right))
    return queue[0] if queue else []

def _run():
    data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
    sorted_data = _iterative_merge_sort(data)
    sys.stdout.write(",".join(str(x) for x in sorted_data))

if __name__ == "__main__":
    _run()