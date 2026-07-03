def generate_fibonacci_sequence(max_n):
    sequence = [0]
    if max_n == 0:
        return sequence
    sequence.append(1)
    for i in range(2, max_n + 1):
        sequence.append(sequence[i-1] + sequence[i-2])
    return sequence

def accumulate_total(sequence):
    total = 0
    for index in range(len(sequence)):
        total += sequence[index]
    return total

def main():
    fib_sequence = generate_fibonacci_sequence(19)
    result = accumulate_total(fib_sequence)
    print(result)

main()