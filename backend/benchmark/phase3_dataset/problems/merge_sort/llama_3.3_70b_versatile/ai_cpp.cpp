#include <iostream>
#include <deque>
using namespace std;

void mergeArraysHelper(const deque<int>& left, const deque<int>& right, deque<int>& result, size_t& i, size_t& j) {
    if (i >= left.size()) {
        while (j < right.size()) result.push_back(right[j++]);
        return;
    }
    if (j >= right.size()) {
        while (i < left.size()) result.push_back(left[i++]);
        return;
    }
    if (left[i] <= right[j]) result.push_back(left[i++]);
    else result.push_back(right[j++]);
}

deque<int> mergeArrays(const deque<int>& left, const deque<int>& right) {
    deque<int> result;
    size_t i = 0, j = 0;
    while (i < left.size() || j < right.size()) {
        mergeArraysHelper(left, right, result, i, j);
    }
    return result;
}

void mergeSortHelper(deque<int>& arr, deque<int>& temp) {
    if (arr.size() <= 1) return;
    size_t mid = arr.size() / 2;
    deque<int> left(arr.begin(), arr.begin() + mid);
    deque<int> right(arr.begin() + mid, arr.end());
    mergeSortHelper(left, temp);
    mergeSortHelper(right, temp);
    temp = mergeArrays(left, right);
    arr = temp;
}

int main() {
    deque<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    deque<int> temp;
    mergeSortHelper(data, temp);
    for (size_t i = 0; i < data.size(); i++) {
        cout << data[i];
        if (i != data.size() - 1) cout << ",";
    }
    cout << endl;
    return 0;
}