import array

def _compute_cell(i, w, dp, weights, values):
    if w < weights[i - 1]:
        return dp[i - 1][w]
    with_item = dp[i - 1][w - weights[i - 1]] + values[i - 1]
    return max(dp[i - 1][w], with_item)

def _build_dp(weights, values, capacity):
    n = len(weights)
    dp = [array.array('i', [0] * (capacity + 1)) for _ in range(n + 1)]
    i = 1
    while i <= n:
        w = 0
        while w <= capacity:
            dp[i][w] = _compute_cell(i, w, dp, weights, values)
            w += 1
        i += 1
    return dp[n][capacity]

def _main():
    weights = [2, 3, 4, 5, 9]
    values = [3, 4, 5, 8, 10]
    capacity = 20
    result = _build_dp(weights, values, capacity)
    print(result)

if __name__ == "__main__":
    _main()