from collections import deque

def _process_prefix_index(i, arr, pref):
    pref[i + 1] = pref[i] + arr[i]

def build_prefix(arr):
    pref = [0] * (len(arr) + 1)
    stack = [0]
    while stack:
        i = stack.pop()
        if i < len(arr):
            _process_prefix_index(i, arr, pref)
            stack.append(i + 1)
    return pref

def _add_range_total(total, pref, l, r):
    return total + (pref[r + 1] - pref[l])

def process_queries(pref, queries):
    total = 0
    idx = 0
    n = len(queries)
    while idx < n:
        l, r = queries[idx]
        total = _add_range_total(total, pref, l, r)
        idx += 1
    return total

def main():
    data = deque([3, 1, 4, 1, 5, 9, 2, 6, 5, 3])
    prefix = build_prefix(list(data))
    queries = [(0, 3), (2, 6), (0, 9), (5, 5)]
    total = process_queries(prefix, queries)
    print(total)

if __name__ == "__main__":
    main()