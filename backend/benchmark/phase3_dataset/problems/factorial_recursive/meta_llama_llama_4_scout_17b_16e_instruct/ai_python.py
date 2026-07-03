from collections import deque

def compute_factorial(n):
    stack = deque([(n, 1)])
    result = 1
    while stack:
        curr_n, curr_mult = stack.pop()
        if curr_n <= 1:
            result *= curr_mult
        else:
            stack.append((curr_n - 1, curr_mult * curr_n))

def accumulate_factorials(n):
    total = 0
    def add_factorial(i):
        nonlocal total
        total += compute_factorial(i)

    def iterate_and_accumulate():
        for i in range(1, n + 1):
            add_factorial(i)

    iterate_and_accumulate()
    return total

def main():
    if not 1 <= 10:
        return
    total = accumulate_factorials(10)
    print(total)

if __name__ == "__main__":
    main()