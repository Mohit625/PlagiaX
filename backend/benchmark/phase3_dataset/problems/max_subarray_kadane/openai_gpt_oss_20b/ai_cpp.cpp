#include <iostream>
#include <deque>
#include <algorithm>

using namespace std;

deque<int> createData() {
    return deque<int>{-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};
}

void processElement(const deque<int>& arr, size_t idx, int& current, int& best) {
    current = max(arr[idx], current + arr[idx]);
    best = max(best, current);
}

int maxSubarray(const deque<int>& arr) {
    if (arr.empty()) return 0;
    int best = arr[0];
    int current = arr[0];
    size_t i = 1;
    while (i < arr.size()) {
        processElement(arr, i, current, best);
        ++i;
    }
    return best;
}

void printResult(int value) {
    cout << value << '\n';
}

int main() {
    deque<int> data = createData();
    int result = maxSubarray(data);
    printResult(result);
    return 0;
}