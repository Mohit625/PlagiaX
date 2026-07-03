#include <iostream>
#include <deque>
#include <utility>

void processSwap(std::deque<int>& arr, int idx) {
    if (arr[idx] > arr[idx + 1]) {
        std::swap(arr[idx], arr[idx + 1]);
    }
}

void innerPass(std::deque<int>& arr, int limit) {
    for (int j = 0; j < limit; j++) {
        processSwap(arr, j);
    }
}

void sortData(std::deque<int>& arr) {
    int n = static_cast<int>(arr.size());
    for (int i = 0; i < n; i++) {
        innerPass(arr, n - i - 1);
    }
}

void printElement(int val, bool isLast) {
    std::cout << val;
    if (!isLast) {
        std::cout << ",";
    }
}

void outputResult(const std::deque<int>& data) {
    size_t sz = data.size();
    for (size_t i = 0; i < sz; i++) {
        bool isLast = (i == sz - 1);
        printElement(data[i], isLast);
    }
    std::cout << std::endl;
}

int main() {
    std::deque<int> data = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};
    sortData(data);
    outputResult(data);
    return 0;
}