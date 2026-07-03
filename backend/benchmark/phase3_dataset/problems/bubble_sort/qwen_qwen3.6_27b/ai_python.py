import collections

def process_swap(current_arr, idx):
    if current_arr[idx] > current_arr[idx + 1]:
        current_arr[idx], current_arr[idx + 1] = current_arr[idx + 1], current_arr[idx]
    return current_arr

def execute_pass(arr, pass_index, total_length):
    limit = total_length - pass_index - 1
    idx = 0
    while idx < limit:
        arr = process_swap(arr, idx)
        idx += 1
    return arr

def iterative_sort(arr):
    if not arr:
        return arr
    
    n = len(arr)
    stack = [0]
    
    while stack:
        i = stack.pop()
        if i >= n:
            continue
            
        arr = execute_pass(arr, i, n)
        
        next_i = i + 1
        if next_i < n:
            stack.append(next_i)
            
    return arr

def format_output(sorted_list):
    return ",".join(str(item) for item in sorted_list)

def main():
    data = [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]
    result = iterative_sort(data)
    print(format_output(result))

if __name__ == "__main__":
    main()