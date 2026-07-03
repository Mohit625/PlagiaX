#include <iostream>
#include <vector>
#include <deque>
using namespace std;

void loop_body1(size_t& idx, const vector<int>& arr, deque<int>& result) {
    while (idx < arr.size()) {
        result.push_back(arr[idx]);
        idx++;
    }
}

void loop_body2(size_t& i, size_t& j, const vector<int>& a, const vector<int>& b, deque<int>& result) {
    while (i < a.size() && j < b.size()) {
        if (a[i] > b[j]) {
            result.push_back(b[j]);
            j++;
        } else {
            result.push_back(a[i]);
            i++;
        }
    }
}

deque<int> merge(const deque<int>& left, const deque<int>& right) {
    deque<int> result;
    size_t i = 0, j = 0;
    loop_body2(i, j, left, right, result);
    if (i < left.size()) loop_body1(i, left, result);
    else if (j < right.size()) loop_body1(j, right, result);
    return result;
}

void split_and_sort(const deque<int>& input, deque<int>& output) {
    if (input.size() <= 1) {
        output = input;
        return;
    }
    deque<int> left, right;
    size_t mid = input.size() / 2;
    for (size_t i = 0; i < mid; ++i) left.push_back(input[i]);
    for (size_t i = mid; i < input.size(); ++i) right.push_back(input[i]);
    
    deque<int> sorted_left, sorted_right;
    split_and_sort(left, sorted_left);
    split_and_sort(right, sorted_right);
    
    output = merge(sorted_left, sorted_right);
}

int main() {
    deque<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    deque<int> sorted;
    split_and_sort(data, sorted);
    
    for (size_t i = 0; i < sorted.size(); ++i) {
        cout << sorted[i];
        if (i != sorted.size() - 1) cout << ",";
    }
    cout << endl;
    return 0;
}