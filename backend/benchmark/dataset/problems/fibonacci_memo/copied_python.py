# copy

memo = {}





def fib(n):

    if n in memo:

        return memo[n]

    if n <= 1:

        return n

    result = fib(n - 1) + fib(n - 2)

    memo[n] = result

    return result





total = 0

for i in range(20):

    total += fib(i)

print(total)
