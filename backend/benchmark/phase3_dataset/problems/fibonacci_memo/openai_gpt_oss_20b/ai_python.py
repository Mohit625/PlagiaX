import collections

def fib(n, memo):
    if n <= 1:
        memo[n] = n
        return n
    if n in memo:
        return memo[n]
    for i in range(2, n + 1):
        if i not in memo:
            memo[i] = memo[i - 1] + memo[i - 2]
    return memo[n]

def iterate_and_add(i, memo):
    return fib(i, memo)

def compute_total(limit, memo):
    total = 0
    idx = 0
    while idx < limit:
        total += iterate_and_add(idx, memo)
        idx += 1
    return total

memo = collections.defaultdict(int)
print(compute_total(20, memo))