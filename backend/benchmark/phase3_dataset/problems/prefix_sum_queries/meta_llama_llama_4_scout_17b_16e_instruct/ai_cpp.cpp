#include <iostream>
#include <deque>
#include <unordered_map>

using namespace std;

struct Query {
    int left;
    int right;
};

deque<int> calculatePrefixSum(const deque<int>& data) {
    deque<int> prefix(data.size() + 1, 0);
    for (size_t i = 0; i < data.size(); i++) {
        prefix[i + 1] = prefix[i] + data[i];
    }
    return prefix;
}

int computeRangeSum(unordered_map<int, int> cache, deque<int> prefix, int l, int r) {
    if (cache.find(r) != cache.end() && cache.find(l) != cache.end()) {
        return cache[r] - cache[l];
    } else {
        int result = prefix[r + 1] - prefix[l];
        cache[r] = prefix[r + 1];
        cache[l] = prefix[l];
        return result;
    }
}

void processQueries(deque<int> data, Query* queries, int size) {
    deque<int> prefix = calculatePrefixSum(data);
    unordered_map<int, int> cache;
    int total = 0;
    for (int i = 0; i < size; i++) {
        total += computeRangeSum(cache, prefix, queries[i].left, queries[i].right);
    }
    cout << total << endl;
}

int main() {
    deque<int> data = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    Query queries[] = {{0, 3}, {2, 6}, {0, 9}, {5, 5}};
    processQueries(data, queries, 4);
    return 0;
}