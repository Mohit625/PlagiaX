def process_list(data, target):
    def find_index():
        left, right = 0, len(data) - 1
        while left <= right:
            mid = (left + right) // 2
            if data[mid] == target:
                return mid
            elif data[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        return -1
    return find_index()


def handle_input():
    data = list(range(0, 200, 2))
    count = 0
    targets = [4, 50, 198, 7, 101]
    for target in targets:
        if process_list(data, target) != -1:
            count += 1
    return count


def main():
    result = handle_input()
    print(result)


main()