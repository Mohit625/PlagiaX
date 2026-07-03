# copy

def binary_search(arr, target):

    low, high = 0, len(arr) - 1

    while low <= high:

        mid = (low + high) // 2

        if arr[mid] == target:

            return mid

        elif arr[mid] < target:

            low = mid + 1

        else:

            high = mid - 1

    return -1





arr = list(range(0, 200, 2))

found = 0

for target in [4, 50, 198, 7, 101]:

    if binary_search(arr, target) != -1:

        found += 1

print(found)
