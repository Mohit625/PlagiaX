def update_prefix(prefix, arr, index):
    prefix[index + 1] = prefix[index] + arr[index]
    return prefix

def generate_prefix_sum(arr):
    prefix = [0] * (len(arr) + 1)
    for i in range(len(arr)):
        update_prefix(prefix, arr, i)
    return prefix

def process_query(prefix, query):
    start, end = query
    return prefix[end + 1] - prefix[start]

def main():
    from collections import deque
    
    data = deque([3, 1, 4, 1, 5, 9, 2, 6, 5, 3])
    queries = deque([(0, 3), (2, 6), (0, 9), (5, 5)])
    
    prefix = generate_prefix_sum(data)
    total = 0
    
    index = 0
    while index < len(queries):
        current_query = queries[index]
        total += process_query(prefix, current_query)
        index += 1
    
    print(total)

if __name__ == "__main__":
    main()