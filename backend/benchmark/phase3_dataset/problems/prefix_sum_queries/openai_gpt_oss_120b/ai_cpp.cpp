#include <iostream>
#include <deque>
#include <array>

using namespace std;

deque<int> makePrefix(const deque<int>& arr) {
    deque<int> pref(arr.size() + 1, 0);
    size_t i = 0;
    while (i < arr.size()) {
        pref[i + 1] = pref[i] + arr[i];
        ++i;
    }
    return pref;
}

int querySum(const deque<int>& pref, int l, int r) {
    return pref[r + 1] - pref[l];
}

int addFromQuery(const deque<int>& pref, const array<int, 2>& q) {
    return querySum(pref, q[0], q[1]);
}

int computeTotal(const deque<int>& pref, const array<array<int, 2>, 4>& queries) {
    int total = 0;
    size_t idx = 0;
    while (idx < queries.size()) {
        total += addFromQuery(pref, queries[idx]);
        ++idx;
    }
    return total;
}

int main() {
    deque<int> data = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    deque<int> prefix = makePrefix(data);
    array<array<int, 2>, 4> queries = {{{0, 3}, {2, 6}, {0, 9}, {5, 5}}};
    cout << computeTotal(prefix, queries) << endl;
    return 0;
}