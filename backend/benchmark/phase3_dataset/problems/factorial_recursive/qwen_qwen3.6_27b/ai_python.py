import collections

def compute_factorial_iterative(n):
    stack = collections.deque([n])
    result = 1
    while stack:
        current = stack.pop()
        if current <= 1:
            continue
        result *= current
        stack.append(current - 1)
    return result

def process_single_value(i):
    return compute_factorial_iterative(i)

def main():
    total = 0
    i = 1
    while i < 11:
        total += process_single_value(i)
        i += 1
    print(total)

if __name__ == "__main__":
    main()