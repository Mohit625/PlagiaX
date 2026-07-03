from collections import defaultdict

def compute_max_value(weights, values, capacity):
    n = len(weights)
    dp = defaultdict(lambda: 0)
    stack = [(0, 0, 0)]
    max_value = 0
    while stack:
        i, w, current_value = stack.pop()
        if i == n:
            max_value = max(max_value, current_value)
            continue
        if w > capacity:
            continue
        dp_key = (i, w)
        if dp_key in dp:
            continue
        dp[dp_key] = 1
        stack.append((i + 1, w, current_value))
        if weights[i] <= w:
            stack.append((i + 1, w - weights[i], current_value + values[i]))
    return max_value


def read_input():
    weights = [2, 3, 4, 5, 9]
    values = [3, 4, 5, 8, 10]
    capacity = 20
    return weights, values, capacity


def main():
    weights, values, capacity = read_input()
    result = compute_max_value(weights, values, capacity)
    print(result)


def helper(w, v, c):
    return compute_max_value(w, v, c)


if __name__ == "__main__":
    main()