#include <iostream>
#include <vector>
#include <deque>
#include <tuple>
#include <algorithm>

std::tuple<std::vector<int>, std::vector<int>, int> get_data() {
    std::vector<int> w = {2, 3, 4, 5, 9};
    std::vector<int> v = {3, 4, 5, 8, 10};
    int c = 20;
    return {w, v, c};
}

void print_result(int res) {
    std::cout << res << std::endl;
}

void inner_iteration(int i, int w, const std::vector<int>& weights, const std::vector<int>& values, std::deque<std::deque<int>>& dp) {
    struct Frame { int ii; int ww; bool after; };
    std::vector<Frame> st;
    st.push_back({i, w, false});
    while (!st.empty()) {
        Frame cur = st.back();
        st.pop_back();
        if (cur.ii == 0 || cur.ww == 0) {
            dp[cur.ii][cur.ww] = 0;
            continue;
        }
        if (dp[cur.ii][cur.ww] != -1) continue;
        if (!cur.after) {
            st.push_back({cur.ii, cur.ww, true});
            if (weights[cur.ii - 1] > cur.ww) {
                st.push_back({cur.ii - 1, cur.ww, false});
            } else {
                st.push_back({cur.ii - 1, cur.ww, false});
                st.push_back({cur.ii - 1, cur.ww - weights[cur.ii - 1], false});
            }
        } else {
            int without = dp[cur.ii - 1][cur.ww];
            int with = 0;
            if (weights[cur.ii - 1] <= cur.ww) {
                with = dp[cur.ii - 1][cur.ww - weights[cur.ii - 1]] + values[cur.ii - 1];
            }
            dp[cur.ii][cur.ww] = std::max(without, with);
        }
    }
}

void outer_iteration(int i, const std::vector<int>& weights, const std::vector<int>& values, int capacity, std::deque<std::deque<int>>& dp) {
    int w = 0;
    while (w <= capacity) {
        inner_iteration(i, w, weights, values, dp);
        ++w;
    }
}

int compute_knapsack(const std::vector<int>& weights, const std::vector<int>& values, int capacity) {
    int n = static_cast<int>(weights.size());
    std::deque<std::deque<int>> dp(n + 1, std::deque<int>(capacity + 1, -1));
    for (int i = 0; i <= n; ++i) dp[i][0] = 0;
    for (int w = 0; w <= capacity; ++w) dp[0][w] = 0;
    int i = 1;
    while (i <= n) {
        outer_iteration(i, weights, values, capacity, dp);
        ++i;
    }
    return dp[n][capacity];
}

int main() {
    auto [weights, values, capacity] = get_data();
    int result = compute_knapsack(weights, values, capacity);
    print_result(result);
    return 0;
}