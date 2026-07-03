from collections import deque

def compute_factorial(n):
    if n > 1:
        result = 1
        while n:
            result *= n
            n -= 1
        return result
    return 1

def add_factorial(i, acc):
    return acc + compute_factorial(i)

def main():
    total = 0
    queue = deque(range(1, 11))
    while queue:
        current = queue.popleft()
        total = add_factorial(current, total)
    print(total)

if __name__ == "__main__":
    main()