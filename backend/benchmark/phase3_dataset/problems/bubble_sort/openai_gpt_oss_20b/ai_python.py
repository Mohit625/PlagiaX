import collections

def get_input():
    return [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]

def swap_if_needed(arr, j):
    if arr[j] <= arr[j + 1]:
        return
    arr[j], arr[j + 1] = arr[j + 1], arr[j]

def inner_pass(arr, n, i):
    j = 0
    limit = n - i - 1
    while j < limit:
        swap_if_needed(arr, j)
        j += 1

def bubble_sort(arr):
    n = len(arr)
    i = 0
    while i < n:
        inner_pass(arr, n, i)
        i += 1
    return arr

def main():
    data = get_input()
    sorted_data = bubble_sort(data)
    print(",".join(str(x) for x in sorted_data))

if __name__ == "__main__":
    main()