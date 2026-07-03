#include <iostream>
#include <deque>
using namespace std;

void mergeStep(const deque<int>& left, const deque<int>& right,
               size_t& i, size_t& j, deque<int>& result) {
    if (left[i] > right[j]) {
        result.push_back(right[j++]);
    } else {
        result.push_back(left[i++]);
    }
}

void copyLeft(const deque<int>& left, size_t& i, deque<int>& result) {
    result.push_back(left[i++]);
}

void copyRight(const deque<int>& right, size_t& j, deque<int>& result) {
    result.push_back(right[j++]);
}

deque<int> mergeTwo(const deque<int>& left, const deque<int>& right) {
    deque<int> result;
    size_t i = 0, j = 0;
    for (; i < left.size() && j < right.size(); ) {
        mergeStep(left, right, i, j, result);
    }
    for (; i < left.size(); ) {
        copyLeft(left, i, result);
    }
    for (; j < right.size(); ) {
        copyRight(right, j, result);
    }
    return result;
}

deque<int> iterativeMergeSort(const deque<int>& arr) {
    if (arr.size() <= 1) return arr;
    deque<deque<int>> subarrays;
    for (size_t idx = 0; idx < arr.size(); ++idx) {
        subarrays.push_back(deque<int>(1, arr[idx]));
    }
    while (subarrays.size() > 1) {
        deque<int> left = subarrays.front(); subarrays.pop_front();
        deque<int> right = subarrays.front(); subarrays.pop_front();
        deque<int> merged = mergeTwo(left, right);
        subarrays.push_back(merged);
    }
    return subarrays.front();
}

void printElementWithComma(const deque<int>& sorted, size_t i, size_t lastIndex) {
    if (i == lastIndex) {
        cout << sorted[i];
    } else {
        cout << sorted[i] << ",";
    }
}

int main() {
    deque<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    deque<int> sorted = iterativeMergeSort(data);
    size_t i = 0;
    size_t last = sorted.size() - 1;
    while (i < sorted.size()) {
        printElementWithComma(sorted, i, last);
        ++i;
    }
    cout << endl;
    return 0;
}