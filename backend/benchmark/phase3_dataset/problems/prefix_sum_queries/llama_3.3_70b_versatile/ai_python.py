from collections import deque

def calculate_prefix_value(arr, i, prefix):
    prefix[i + 1] = prefix[i] + arr[i]

def build_prefix(arr):
    prefix = [0] * (len(arr) + 1)
    for i in range(len(arr)):
        calculate_prefix_value(arr, i, prefix)
    return prefix

def calculate_range_sum(prefix, l, r):
    return prefix[r + 1] - prefix[l]

def process_query(prefix, query):
    return calculate_range_sum(prefix, query[0], query[1])

def main():
    data = deque([3, 1, 4, 1, 5, 9, 2, 6, 5, 3])
    prefix = build_prefix(data)
    queries = deque([(0, 3), (2, 6), (0, 9), (5, 5)])
    total = 0
    while queries:
        query = queries.popleft()
        total += process_query(prefix, query)
    print(total)

main()