#include <iostream>
#include <vector>
#include <algorithm>
#include <deque>

using namespace std;

void process_row_iteration(int i, int w, int capacity, const vector<int>& weights, const vector<int>& values, vector<vector<int>>& dp) {
    dp[i][w] = dp[i - 1][w];
    if (weights[i - 1] <= w) {
        int withItem = dp[i - 1][w - weights[i - 1]] + values[i - 1];
        if (withItem > dp[i][w]) {
            dp[i][w] = withItem;
        }
    }
}

void process_outer_iteration(int i, int capacity, const vector<int>& weights, const vector<int>& values, vector<vector<int>>& dp) {
    for (int w = 0; w <= capacity; w++) {
        process_row_iteration(i, w, capacity, weights, values, dp);
    }
}

int solve_knapsack_iterative(const vector<int>& weights, const vector<int>& values, int capacity) {
    int n = weights.size();
    vector<vector<int>> dp(n + 1, vector<int>(capacity + 1, 0));
    
    deque<int> row_stack;
    for (int i = 1; i <= n; i++) {
        row_stack.push_back(i);
    }
    
    while (!row_stack.empty()) {
        int i = row_stack.front();
        row_stack.pop_front();
        process_outer_iteration(i, capacity, weights, values, dp);
    }
    
    return dp[n][capacity];
}

void print_result(int result) {
    cout << result << endl;
}

int main() {
    vector<int> weights = {2, 3, 4, 5, 9};
    vector<int> values = {3, 4, 5, 8, 10};
    int capacity = 20;
    
    int result = solve_knapsack_iterative(weights, values, capacity);
    print_result(result);
    
    return 0;
}