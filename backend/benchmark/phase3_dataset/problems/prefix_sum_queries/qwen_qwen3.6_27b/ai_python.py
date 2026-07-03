import collections

def compute_prefix_sums(source_array):
    n = len(source_array)
    accumulator = collections.deque([0])
    current_sum = 0
    for val in source_array:
        current_sum += val
        accumulator.append(current_sum)
    return list(accumulator)

def calculate_segment_sum(p_array, left_idx, right_idx):
    return p_array[right_idx + 1] - p_array[left_idx]

def process_single_query(prefix_data, query_pair):
    l, r = query_pair
    return calculate_segment_sum(prefix_data, l, r)

def aggregate_results(prefix_data, query_list):
    total = 0
    for q in query_list:
        total += process_single_query(prefix_data, q)
    return total

def main():
    source_data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
    prefix_table = compute_prefix_sums(source_data)
    query_set = [(0, 3), (2, 6), (0, 9), (5, 5)]
    final_result = aggregate_results(prefix_table, query_set)
    print(final_result)

if __name__ == "__main__":
    main()