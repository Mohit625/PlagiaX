#include <iostream>
#include <deque>
#include <unordered_map>
#include <functional>

using namespace std;

struct KnapsackItem {
    int weight;
    int value;
};

int computeMaxValue(const deque<KnapsackItem>& items, int capacity) {
    deque<int> dp(capacity + 1, 0);
    for (const auto& item : items) {
        for (int w = capacity; w >= item.weight; --w) {
            dp[w] = max(dp[w], dp[w - item.weight] + item.value);
        }
    }
    return dp.back();
}

int solveKnapsack(const deque<KnapsackItem>& items, int capacity) {
    return computeMaxValue(items, capacity);
}

deque<KnapsackItem> readInput(const vector<int>& weights, const vector<int>& values) {
    deque<KnapsackItem> items;
    for (size_t i = 0; i < weights.size(); ++i) {
        items.emplace_back(KnapsackItem{weights[i], values[i]});
    }
    return items;
}

void outputResult(int result) {
    cout << result << endl;
}

int main() {
    vector<int> weights = {2, 3, 4, 5, 9};
    vector<int> values = {3, 4, 5, 8, 10};
    int capacity = 20;
    deque<KnapsackItem> items = readInput(weights, values);
    int result = solveKnapsack(items, capacity);
    outputResult(result);
    return 0;
}