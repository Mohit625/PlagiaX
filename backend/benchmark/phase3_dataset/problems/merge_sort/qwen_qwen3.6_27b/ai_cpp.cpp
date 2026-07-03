#include <iostream>
#include <vector>
#include <deque>
#include <stack>

using namespace std;

void processMergeStep(const deque<int>& left, const deque<int>& right, deque<int>& result, size_t& i, size_t& j) {
    if (i < left.size() && j < right.size()) {
        if (left[i] <= right[j]) {
            result.push_back(left[i]);
            i++;
        } else {
            result.push_back(right[j]);
            j++;
        }
    }
}

deque<int> performMerge(const deque<int>& left, const deque<int>& right) {
    deque<int> result;
    size_t i = 0;
    size_t j = 0;

    while (i < left.size() && j < right.size()) {
        processMergeStep(left, right, result, i, j);
    }

    while (i < left.size()) {
        result.push_back(left[i]);
        i++;
    }

    while (j < right.size()) {
        result.push_back(right[j]);
        j++;
    }

    return result;
}

deque<int> iterativeMergeSort(const deque<int>& arr) {
    if (arr.size() <= 1) {
        return arr;
    }

    vector<pair<deque<int>, int>> segments;
    for (const auto& val : arr) {
        deque<int> single;
        single.push_back(val);
        segments.push_back({single, 0});
    }

    while (segments.size() > 1) {
        vector<pair<deque<int>, int>> nextSegments;
        for (size_t idx = 0; idx < segments.size(); idx += 2) {
            deque<int> left = segments[idx].first;
            deque<int> right;
            if (idx + 1 < segments.size()) {
                right = segments[idx + 1].first;
            } else {
                right = segments[idx].first;
            }
            deque<int> merged = performMerge(left, right);
            nextSegments.push_back({merged, 0});
        }
        segments = nextSegments;
    }

    return segments[0].first;
}

void printElement(int val, bool isLast) {
    cout << val;
    if (!isLast) {
        cout << ",";
    }
}

int main() {
    deque<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    deque<int> sorted = iterativeMergeSort(data);

    size_t count = sorted.size();
    for (size_t i = 0; i < count; i++) {
        bool isLast = (i == count - 1);
        printElement(sorted[i], isLast);
    }
    cout << endl;

    return 0;
}