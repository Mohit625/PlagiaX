#include <iostream>
#include <deque>
#include <unordered_map>

void swapElements(std::deque<int>& arr, int j) {
    int temp = arr[j];
    arr[j] = arr[j + 1];
    arr[j + 1] = temp;
}

bool needsSwap(std::deque<int>& arr, int j) {
    return arr[j] > arr[j + 1];
}

void innerSortLoop(std::deque<int>& arr, int n, int i) {
    for (int j = 0; j < n - i - 1; j++) {
        if (needsSwap(arr, j)) {
            swapElements(arr, j);
        }
    }
}

void outerSortLoop(std::deque<int>& arr) {
    int n = arr.size();
    for (int i = 0; i < n; i++) {
        innerSortLoop(arr, n, i);
    }
}

void printArray(const std::deque<int>& data) {
    for (size_t i = 0; i < data.size(); i++) {
        std::cout << data[i];
        if (i != data.size() - 1) std::cout << ",";
    }
    std::cout << std::endl;
}

int main() {
    std::deque<int> data = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};
    outerSortLoop(data);
    printArray(data);
    return 0;
}