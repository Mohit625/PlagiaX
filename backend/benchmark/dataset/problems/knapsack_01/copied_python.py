# copy

def knapsack(weights, values, capacity):

    n = len(weights)

    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):

        for w in range(capacity + 1):

            dp[i][w] = dp[i - 1][w]

            if weights[i - 1] <= w:

                with_item = dp[i - 1][w - weights[i - 1]] + values[i - 1]

                dp[i][w] = max(dp[i][w], with_item)

    return dp[n][capacity]





weights = [2, 3, 4, 5, 9]

values = [3, 4, 5, 8, 10]

capacity = 20

print(knapsack(weights, values, capacity))
