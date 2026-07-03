from collections import defaultdict

memo = defaultdict(lambda: None)


def compute_fib(n):
    stack = [(n, False)]
    while stack:
        cur, processed = stack.pop()
        if memo[cur] is not None:
            continue
        if cur <= 1:
            memo[cur] = cur
            continue
        if processed:
            memo[cur] = memo[cur - 1] + memo[cur - 2]
        else:
            stack.append((cur, True))
            stack.append((cur - 1, False))
            stack.append((cur - 2, False))
    return memo[n]


def add_fib(i, total):
    return total + compute_fib(i)


def main():
    total = 0
    i = 0
    while i < 20:
        total = add_fib(i, total)
        i += 1
    print(total)


if __name__ == "__main__":
    main()