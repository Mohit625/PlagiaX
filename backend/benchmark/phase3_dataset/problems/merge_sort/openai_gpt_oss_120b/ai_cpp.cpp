#include <iostream>
#include <vector>
#include <deque>
#include <algorithm>
using namespace std;

void mergeStepBody(const vector<int>& left, const vector<int>& right, size_t& i, size_t& j, deque<int>& result) {
    if (left[i] > right[j]) {
        result.push_back(right[j]);
        ++j;
    } else {
        result.push_back(left[i]);
        ++i;
    }
}

void copyLeftBody(const vector<int>& left, size_t& i, deque<int>& result) {
    result.push_back(left[i]);
    ++i;
}

void copyRightBody(const vector<int>& right, size_t& j, deque<int>& result) {
    result.push_back(right[j]);
    ++j;
}

vector<int> mergeArraysIter(const vector<int>& left, const vector<int>& right) {
    deque<int> result;
    size_t i = 0, j = 0;
    for (; i < left.size() && j < right.size(); ) {
        mergeStepBody(left, right, i, j, result);
    }
    for (; i < left.size(); ) {
        copyLeftBody(left, i, result);
    }
    for (; j < right.size(); ) {
        copyRightBody(right, j, result);
    }
    return vector<int>(result.begin(), result.end());
}

void mergeChunk(vector<int>& data, size_t start, size_t width) {
    size_t mid = min(start + width, data.size());
    size_t end = min(start + 2 * width, data.size());
    vector<int> left(data.begin() + start, data.begin() + mid);
    vector<int> right(data.begin() + mid, data.begin() + end);
    vector<int> merged = mergeArraysIter(left, right);
    for (size_t k = 0; k < merged.size(); ++k) {
        data[start + k] = merged[k];
    }
}

void processSegment(vector<int>& data, size_t& i, size_t width) {
    mergeChunk(data, i, width);
    i += 2 * width;
}

vector<int> mergeSortIter(const vector<int>& arr) {
    vector<int> work = arr;
    size_t n = work.size();
    for (size_t width = 1; width < n; width *= 2) {
        size_t i = 0;
        while (i < n) {
            processSegment(work, i, width);
        }
    }
    return work;
}

void outputElement(const vector<int>& sorted, size_t idx) {
    cout << sorted[idx];
    if (idx != sorted.size() - 1) cout << ",";
}

int main() {
    vector<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    vector<int> sorted = mergeSortIter(data);
    size_t i = 0;
    while (i < sorted.size()) {
        outputElement(sorted, i);
        ++i;
    }
    cout << endl;
    return 0;
}