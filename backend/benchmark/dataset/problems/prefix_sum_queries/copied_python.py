# copy

def build_prefix(arr):

    prefix = [0] * (len(arr) + 1)

    for i in range(len(arr)):

        prefix[i + 1] = prefix[i] + arr[i]

    return prefix





def range_sum(prefix, l, r):

    return prefix[r + 1] - prefix[l]





data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]

prefix = build_prefix(data)

queries = [(0, 3), (2, 6), (0, 9), (5, 5)]

total = 0

for l, r in queries:

    total += range_sum(prefix, l, r)

print(total)
