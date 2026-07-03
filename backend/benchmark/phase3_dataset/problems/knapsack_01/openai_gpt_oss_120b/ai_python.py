def update_cell(i, w, dp, weights, values):
    dp[i][w] = dp[i - 1][w]
    if weights[i - 1] > w:
        return
    with_item = dp[i - 1][w - weights[i - 1]] + values[i - 1]
    if with_item > dp[i][w]:
        dp[i][w] = with_item


def inner_loop(i, dp, weights, values, capacity):
    w = 0
    while w <= capacity:
        update_cell(i, w, dp, weights, values)
        w += 1


def compute_knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    i = 1
    while i <= n:
        inner_loop(i, dp, weights, values, capacity)
        i += 1
    return dp[n][capacity]


def main():
    weights = [2, 3, 4, 5, 9]
    values = [3, 4, 5, 8, 10]
    capacity = 20
    print(compute_knapsack(weights, values, capacity))


if __name__ == "__main__":
    main()