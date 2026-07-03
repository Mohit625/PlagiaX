from collections import deque

def swap_elements(arr, i, j):
    arr[i], arr[j] = arr[j], arr[i]

def is_sorted(arr):
    return all(arr[i] <= arr[i + 1] for i in range(len(arr) - 1))

def sort_pass(arr, n, i):
    for j in range(n - i - 1):
        if arr[j] > arr[j + 1]:
            swap_elements(arr, j, j + 1)

def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        sort_pass(arr, n, i)
    return arr

def process_data(data):
    sorted_data = bubble_sort(data)
    return sorted_data

def main():
    data = deque([64, 34, 25, 12, 22, 11, 90, 5, 77, 1])
    sorted_data = process_data(list(data))
    print(",".join(str(x) for x in sorted_data))

if __name__ == "__main__":
    main()