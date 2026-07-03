from collections import defaultdict, deque

def compute_fib(n, memo, results):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    result = results[n-1] + results[n-2]
    memo[n] = result
    return result

def fib(n):
    memo = defaultdict(int)
    results = [0]*(n+1)
    results[0] = 0
    results[1] = 1
    for i in range(2, n+1):
        results[i] = compute_fib(i, memo, results)
    return results[n]

def calculate_total(n):
    total = 0
    for i in range(n):
        total += fib(i)
    return total

def main():
    n = 20
    total = calculate_total(n)
    print(total)

if __name__ == "__main__":
    main()