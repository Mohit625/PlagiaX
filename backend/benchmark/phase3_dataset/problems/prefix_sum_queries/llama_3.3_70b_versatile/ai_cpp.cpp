#include <iostream>
#include <deque>
using namespace std;

int calculateRangeSum(const deque<int>& prefix, int left, int right) {
    return prefix[right + 1] - prefix[left];
}

deque<int> buildPrefix(const deque<int>& arr) {
    deque<int> prefix;
    prefix.push_back(0);
    int sum = 0;
    for (int num : arr) {
        sum += num;
        prefix.push_back(sum);
    }
    return prefix;
}

void processQuery(const deque<int>& prefix, int left, int right, int& total) {
    total += calculateRangeSum(prefix, left, right);
}

int main() {
    deque<int> data = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    deque<int> prefix = buildPrefix(data);
    int queries[][2] = {{0, 3}, {2, 6}, {0, 9}, {5, 5}};
    int total = 0;
    int i = 0;
    while (i < 4) {
        processQuery(prefix, queries[i][0], queries[i][1], total);
        i++;
    }
    cout << total << endl;
    return 0;
}