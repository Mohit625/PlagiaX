import collections


def compute_fib_iterative(target):
    cache = collections.defaultdict(int)
    stack = [target]
    while stack:
        current = stack[-1]
        if current <= 1:
            cache[current] = current
            stack.pop()
            continue
        if cache[current]:
            stack.pop()
            continue
        if not cache[current - 1]:
            stack.append(current - 1)
            continue
        if not cache[current - 2]:
            stack.append(current - 2)
            continue
        cache[current] = cache[current - 1] + cache[current - 2]
        stack.pop()
    return cache[target]


def process_single_value(index, accumulator):
    return accumulator + compute_fib_iterative(index)


def main():
    total = 0
    i = 0
    limit = 20
    while i < limit:
        total = process_single_value(i, total)
        i += 1
    print(total)


if __name__ == "__main__":
    main()