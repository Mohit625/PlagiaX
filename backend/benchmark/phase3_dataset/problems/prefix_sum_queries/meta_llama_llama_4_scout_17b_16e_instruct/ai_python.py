from collections import deque

def compute_prefix_sum(data):
    prefix_sum = [0] * (len(data) + 1)
    for value in data:
        prefix_sum.append(prefix_sum[-1] + value)
    return prefix_sum

def process_query(prefix_sum, query):
    left, right = query
    return prefix_sum[right + 1] - prefix_sum[left]

def range_sum_iterator(prefix_sum, queries):
    total = 0
    for query in queries:
        total += process_query(prefix_sum, query)
    yield total

def main():
    data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    prefix_sum = compute_prefix_sum(data)
    queries = deque([(0, 3), (2, 6), (0, 9), (5, 5)])
    total = 0
    while queries:
        query = queries.popleft()
        total += process_query(prefix_sum, query)
    print(total)

if __name__ == "__main__":
    main()