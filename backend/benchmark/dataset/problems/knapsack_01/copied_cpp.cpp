// copy

#include <iostream>

#include <vector>

#include <algorithm>

using namespace std;



int knapsack(const vector<int>& weights, const vector<int>& values, int capacity) {

    int n = weights.size();

    vector<vector<int>> dp(n + 1, vector<int>(capacity + 1, 0));

    for (int i = 1; i <= n; i++) {

        for (int w = 0; w <= capacity; w++) {

            dp[i][w] = dp[i - 1][w];

            if (weights[i - 1] <= w) {

                int withItem = dp[i - 1][w - weights[i - 1]] + values[i - 1];

                dp[i][w] = max(dp[i][w], withItem);

            }

        }

    }

    return dp[n][capacity];

}



int main() {

    vector<int> weights = {2, 3, 4, 5, 9};

    vector<int> values = {3, 4, 5, 8, 10};

    int capacity = 20;

    cout << knapsack(weights, values, capacity) << endl;

    return 0;

}
