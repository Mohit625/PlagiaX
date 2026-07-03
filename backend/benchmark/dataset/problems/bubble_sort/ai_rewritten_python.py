def bubble_sort(arr):
    length = len(arr)
    for outer in range(length):
        perform_inner_pass(arr, outer)
    return arr

def perform_inner_pass(arr, outer_step):
    boundary = len(arr) - outer_step - 1
    iterate_and_compare(arr, boundary, outer_step)

def iterate_and_compare(arr, limit, outer_step):
    index = 0
    while index < limit:
        process_element_pair(arr, index)
        index += 1

def process_element_pair(arr, index):
    if arr[index] <= arr[index + 1]:
        return
    arr[index], arr[index + 1] = arr[index + 1], arr[index]

data = [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]
result = bubble_sort(data)
print(','.join(str(item) for item in result))