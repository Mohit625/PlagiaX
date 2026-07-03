from collections import deque

def get_numbers():
    return deque(range(1, 11))

def compute_factorial_iter(n):
    if n > 1:
        result = 1
        for k in range(2, n + 1):
            result *= k
        return result
    return 1

def process_iteration(i, acc):
    acc[0] += compute_factorial_iter(i)

def print_total(total):
    print(total)

def main():
    total = [0]
    numbers = get_numbers()
    while numbers:
        i = numbers.popleft()
        process_iteration(i, total)
    print_total(total[0])

if __name__ == "__main__":
    main()