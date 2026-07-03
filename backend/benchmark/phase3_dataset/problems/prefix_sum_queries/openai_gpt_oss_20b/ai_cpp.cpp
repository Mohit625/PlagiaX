#include <iostream>
#include <deque>
#include <array>
using namespace std;

void prefixStep(const deque<int>& data, deque<int>& prefix, size_t idx) {
    prefix[idx + 1] = prefix[idx] + data[idx];
}

void computePrefix(const deque<int>& data, deque<int>& prefix) {
    size_t i = 0;
    while (i < data.size()) {
        prefixStep(data, prefix, i);
        ++i;
    }
}

int rangeSum(const deque<int>& prefix, int l, int r) {
    return prefix[r + 1] - prefix[l];
}

void queryStep(const deque<int>& prefix, const array<int, 2>& q, int& acc) {
    acc += rangeSum(prefix, q[0], q[1]);
}

int main() {
    deque<int> data = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    deque<int> prefix(data.size() + 1, 0);
    computePrefix(data, prefix);

    array<array<int, 2>, 4> queries = {{{0, 3}, {2, 6}, {0, 9}, {5, 5}}};
    int total = 0;
    size_t idx = 0;
    while (idx < queries.size()) {
        queryStep(prefix, queries[idx], total);
        ++idx;
    }
    cout << total << '\n';
    return 0;
}