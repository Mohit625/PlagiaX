#include <iostream>
#include <deque>
#include <algorithm>
using namespace std;

int findMax(const deque<int>& values) {
    return *max_element(values.begin(), values.end());
}

int calculateNewCurrent(int current, int value) {
    return max(value, current + value);
}

int calculateNewBest(int best, int current) {
    return max(best, current);
}

int maxSubarrayHelper(const deque<int>& arr, int& best, int& current) {
    if (arr.empty()) {
        return best;
    }
    int value = arr.front();
    arr.pop_front();
    current = calculateNewCurrent(current, value);
    best = calculateNewBest(best, current);
    return maxSubarrayHelper(arr, best, current);
}

int maxSubarray(const deque<int>& arr) {
    int best = arr.front();
    int current = arr.front();
    deque<int> remaining(arr.begin() + 1, arr.end());
    while (!remaining.empty()) {
        int value = remaining.front();
        remaining.pop_front();
        current = calculateNewCurrent(current, value);
        best = calculateNewBest(best, current);
    }
    return best;
}

int main() {
    deque<int> data = {-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};
    cout << maxSubarray(data) << endl;
    return 0;
}