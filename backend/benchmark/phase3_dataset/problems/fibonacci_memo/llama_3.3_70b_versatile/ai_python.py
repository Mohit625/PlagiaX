from collections import defaultdict, deque

def handle_input(n):
    return n

def calculate_fib(n, memo):
    if n <= 1:
        return n
    return memo[n - 1] + memo[n - 2]

def calculate_memo(n):
    memo = defaultdict(int)
    memo[0] = 0
    memo[1] = 1
    queue = deque(range(2, n + 1))
    while queue:
        current = queue.popleft()
        memo[current] = calculate_fib(current, memo)
    return memo

def main():
    n = 20
    memo = calculate_memo(n)
    total = sum(memo[i] for i in range(n))
    print(total)

main()