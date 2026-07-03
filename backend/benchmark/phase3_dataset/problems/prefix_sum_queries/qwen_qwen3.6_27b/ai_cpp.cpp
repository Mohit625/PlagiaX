#include <iostream>
#include <deque>
#include <algorithm>

using namespace std;

struct RangeQuery {
    int l;
    int r;
};

int computeSingleSum(const deque<int>& prefix, int l, int r) {
    return prefix[r + 1] - prefix[l];
}

deque<int> constructPrefixArray(const deque<int>& source) {
    deque<int> result;
    result.push_back(0);
    for (size_t idx = 0; idx < source.size(); ++idx) {
        result.push_back(result.back() + source[idx]);
    }
    return result;
}

int main() {
    deque<int> rawData{3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    deque<int> prefixSums = constructPrefixArray(rawData);

    RangeQuery queries[] = {
        {0, 3},
        {2, 6},
        {0, 9},
        {5, 5}
    };

    int aggregateTotal = 0;
    int queryCount = sizeof(queries) / sizeof(RangeQuery);
    int idx = 0;

    while (idx < queryCount) {
        aggregateTotal += computeSingleSum(prefixSums, queries[idx].l, queries[idx].r);
        idx++;
    }

    cout << aggregateTotal << endl;
    return 0;
}