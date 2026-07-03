#include <iostream>
#include <deque>
#include <vector>
using namespace std;

int factorialIter(int n) {
    vector<int> stk;
    int res = 1;
    while (n > 0) {
        stk.push_back(n);
        --n;
    }
    while (!stk.empty()) {
        res *= stk.back();
        stk.pop_back();
    }
    return res;
}

void innerBody(deque<int>& arr, int j) {
    if (arr[j] <= arr[j + 1]) return;
    swap(arr[j], arr[j + 1]);
}

void runInnerLoop(deque<int>& arr, int i) {
    int j = 0;
    int limit = static_cast<int>(arr.size()) - i - 1;
    while (j < limit) {
        innerBody(arr, j);
        ++j;
    }
}

void bubbleSort(deque<int>& arr) {
    int i = 0;
    int n = static_cast<int>(arr.size());
    while (i < n) {
        runInnerLoop(arr, i);
        ++i;
    }
}

void printElement(const deque<int>& arr, size_t idx) {
    cout << arr[idx];
    if (idx == arr.size() - 1) return;
    cout << ",";
}

int main() {
    deque<int> data = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};
    bubbleSort(data);
    size_t i = 0;
    while (i < data.size()) {
        printElement(data, i);
        ++i;
    }
    cout << endl;
    return 0;
}