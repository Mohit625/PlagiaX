#include <iostream>
#include <deque>
#include <algorithm>
using namespace std;

int calculateWithItem(const deque<deque<int>>& dp, const deque<int>& weights, const deque<int>& values, int i, int w) {
    return dp[i - 1][w - weights[i - 1]] + values[i - 1];
}

int calculateMaxValue(const deque<deque<int>>& dp, int i, int w, int withItem) {
    return max(dp[i][w], withItem);
}

void fillDP(deque<deque<int>>& dp, const deque<int>& weights, const deque<int>& values, int capacity) {
    deque<int> currentRow(capacity + 1, 0);
    for (int i = 1; i <= weights.size(); i++) {
        deque<int> nextRow(capacity + 1, 0);
        for (int w = 0; w <= capacity; w++) {
            nextRow[w] = currentRow[w];
            if (weights[i - 1] <= w) {
                int withItem = calculateWithItem(dp, weights, values, i, w);
                nextRow[w] = calculateMaxValue(dp, i, w, withItem);
            }
        }
        dp.push_back(nextRow);
        currentRow = nextRow;
    }
}

int knapsack(const deque<int>& weights, const deque<int>& values, int capacity) {
    if (weights.empty() || values.empty()) return 0;
    deque<deque<int>> dp;
    fillDP(dp, weights, values, capacity);
    return dp.back().back();
}

int main() {
    deque<int> weights = {2, 3, 4, 5, 9};
    deque<int> values = {3, 4, 5, 8, 10};
    int capacity = 20;
    cout << knapsack(weights, values, capacity) << endl;
    return 0;
}