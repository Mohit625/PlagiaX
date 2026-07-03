from collections import deque

def bubble_sort_step(arr, i, n):
    if i >= n:
        return arr
    swapped = False
    for j in range(n - i - 1):
        if arr[j] > arr[j + 1]:
            arr[j], arr[j + 1] = arr[j + 1], arr[j]
            swapped = True
    return (arr, swapped)

def bubble_sort(arr):
    n = len(arr)
    iterations = 0
    while iterations < n:
        arr, swapped = bubble_sort_step(arr, iterations, n)
        if not swapped:
            break
        iterations += 1
    return arr

def input_handler():
    return [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]

def output_handler(sorted_data):
    print(",".join(str(x) for x in sorted_data))

def main():
    data = input_handler()
    sorted_data = bubble_sort(data)
    output_handler(sorted_data)

def guard_clause_bubble_sort(arr):
    if not arr:
        return arr
    n = len(arr)
    iterations = 0
    while iterations < n:
        arr, swapped = bubble_sort_step(arr, iterations, n)
        if not swapped:
            break
        iterations += 1
    return arr

def final_bubble_sort(arr):
    if len(arr) <= 1:
        return guard_clause_bubble_sort(arr)
    return guard_clause_bubble_sort(arr)

def main_wrapper():
    data = input_handler()
    sorted_data = final_bubble_sort(data)
    output_handler(sorted_data)

if __name__ == "__main__":
    main_wrapper()