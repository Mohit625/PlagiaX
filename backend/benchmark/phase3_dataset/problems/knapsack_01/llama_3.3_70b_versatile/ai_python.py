from collections import deque

def calculate_max_value(weights, values, capacity):
    return calculate_knapsack(weights, values, capacity)

def calculate_knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    queue = deque(range(1, n + 1))
    while queue:
        i = queue.popleft()
        for w in range(capacity + 1):
            max_value = dp[i - 1][w]
            if not (weights[i - 1] > w):
                with_item = dp[i - 1][w - weights[i - 1]] + values[i - 1]
                max_value = max(max_value, with_item)
            dp[i][w] = max_value
    return dp[n][capacity]

def main():
    weights = [2, 3, 4, 5, 9]
    values = [3, 4, 5, 8, 10]
    capacity = 20
    max_value = calculate_max_value(weights, values, capacity)
    print(max_value)

if __name__ == "__main__":
    main()