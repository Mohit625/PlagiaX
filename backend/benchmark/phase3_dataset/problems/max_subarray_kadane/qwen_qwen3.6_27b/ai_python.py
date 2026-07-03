import collections

def process_element(current_val, new_val):
    if current_val < 0:
        return new_val
    return current_val + new_val

def update_best(best_val, current_val):
    if current_val > best_val:
        return current_val
    return best_val

def compute_max_subarray(arr):
    if not arr:
        return 0
    
    best = arr[0]
    current = arr[0]
    
    queue = collections.deque(arr[1:])
    
    while queue:
        x = queue.popleft()
        current = process_element(current, x)
        best = update_best(best, current)
        
    return best

def run():
    data = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
    result = compute_max_subarray(data)
    print(result)

if __name__ == "__main__":
    run()