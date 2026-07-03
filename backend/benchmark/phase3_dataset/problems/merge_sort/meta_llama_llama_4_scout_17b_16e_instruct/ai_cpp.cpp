#include <iostream>
#include <deque>
#include <functional>

std::deque<int> mergeArrays(const std::deque<int>& left, const std::deque<int>& right) {
    std::deque<int> result;
    auto process = [&](const std::deque<int>& arr, size_t& index) {
        while (index < arr.size()) {
            result.push_back(arr[index++]);
        }
    };

    size_t i = 0, j = 0;
    while (i < left.size() && j < right.size()) {
        if (left[i] <= right[j]) {
            result.push_back(left[i++]);
        } else {
            result.push_back(right[j++]);
        }
    }

    process(left, i);
    process(right, j);
    return result;
}

std::deque<int> mergeSort(std::deque<int> arr) {
    if (arr.size() <= 1) return arr;

    std::deque<std::deque<int>> stack;
    for (const auto& elem : arr) {
        stack.push_back({elem});
    }

    while (stack.size() > 1) {
        std::deque<std::deque<int>> newStack;
        for (size_t i = 0; i < stack.size(); i += 2) {
            if (i + 1 < stack.size()) {
                newStack.push_back(mergeArrays(stack[i], stack[i + 1]));
            } else {
                newStack.push_back(stack[i]);
            }
        }
        stack = newStack;
    }

    return stack[0];
}

void printArray(const std::deque<int>& arr) {
    for (size_t i = 0; i < arr.size(); i++) {
        std::cout << arr[i];
        if (i != arr.size() - 1) std::cout << ",";
    }
    std::cout << std::endl;
}

int main() {
    std::deque<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    std::deque<int> sorted = mergeSort(data);
    printArray(sorted);
    return 0;
}