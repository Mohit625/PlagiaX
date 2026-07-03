from collections import deque

def input_handler():
    return range(1, 11)

def compute_factorial(n):
    stack = deque([(n, 1)])
    while stack:
        n, acc = stack.pop()
        if n <= 1:
            return acc
        stack.append((n - 1, n * acc))
    return None

def core_computation(numbers):
    return [compute_factorial(n) for n in numbers]

def output_handler(numbers):
    total = sum(numbers)
    print(total)

def main():
    numbers = input_handler()
    results = core_computation(numbers)
    output_handler(results)

if __name__ == "__main__":
    main()