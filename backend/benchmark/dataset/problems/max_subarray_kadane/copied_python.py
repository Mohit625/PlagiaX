# copy

def max_subarray(arr):

    best = arr[0]

    current = arr[0]

    for x in arr[1:]:

        current = max(x, current + x)

        best = max(best, current)

    return best





data = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]

print(max_subarray(data))
