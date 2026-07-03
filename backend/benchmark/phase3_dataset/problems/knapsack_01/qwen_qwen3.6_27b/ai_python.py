import sys
from collections import deque

def process_row(prev_row, current_weight, current_value, capacity):
    new_row = [0] * (capacity + 1)
    for w in range(capacity + 1):
        new_row[w] = prev_row[w]
        if current_weight <= w:
            candidate = prev_row[w - current_weight] + current_value
            if candidate > new_row[w]:
                new_row[w] = candidate
    return new_row

def compute_knapsack(weights, values, capacity):
    n = len(weights)
    prev_row = [0] * (capacity + 1)
    
    items = deque(zip(weights, values))
    
    while items:
        w_item, v_item = items.popleft()
        prev_row = process_row(prev_row, w_item, v_item, capacity)
        
    return prev_row[capacity]

def main():
    weights = [2, 3, 4, 5, 9]
    values = [3, 4, 5, 8, 10]
    capacity = 20
    
    result = compute_knapsack(weights, values, capacity)
    print(result)

if __name__ == "__main__":
    main()