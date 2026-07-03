#include <iostream>
#include <deque>
#include <algorithm>
using namespace std;

void processCell(int i, int w, deque<deque<int>>& dp, const deque<int>& weights, const deque<int>& values, int capacity) {
    dp[i][w] = dp[i - 1][w];
    if (w < weights[i - 1]) return;
    int withItem = dp[i - 1][w - weights[i - 1]] + values[i - 1];
    dp[i][w] = max(dp[i][w], withItem);
}

void processRow(int i, deque<deque<int>>& dp, const deque<int>& weights, const deque<int>& values, int capacity) {
    int w = 0;
    while (w <= capacity) {
        processCell(i, w, dp, weights, values, capacity);
        ++w;
    }
}

int computeKnapsack(const deque<int>& weights, const deque<int>& values, int capacity) {
    int n = weights.size();
    deque<deque<int>> dp(n + 1, deque<int>(capacity + 1, 0));
    int i = 1;
    while (i <= n) {
        processRow(i, dp, weights, values, capacity);
        ++i;
    }
    return dp[n][capacity];
}

int main() {
    deque<int> weights = {2, 3, 4, 5, 9};
    deque<int> values = {3, 4, 5, 8, 10};
    int capacity = 20;
    cout << computeKnapsack(weights, values, capacity) << endl;
    return 0;
}