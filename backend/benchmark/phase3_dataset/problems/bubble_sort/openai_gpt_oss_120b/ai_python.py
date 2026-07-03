import sys

def maybe_swap(seq, idx):
    if seq[idx] <= seq[idx + 1]:
        return
    seq[idx], seq[idx + 1] = seq[idx + 1], seq[idx]

def inner_pass(seq, n, i):
    j = 0
    limit = n - i - 1
    while j < limit:
        maybe_swap(seq, j)
        j += 1

def bubble_sort_iter(seq):
    n = len(seq)
    i = 0
    while i < n:
        inner_pass(seq, n, i)
        i += 1
    return seq

def main():
    data = [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]
    sorted_data = bubble_sort_iter(data)
    sys.stdout.write(",".join(str(x) for x in sorted_data))

if __name__ == "__main__":
    main()