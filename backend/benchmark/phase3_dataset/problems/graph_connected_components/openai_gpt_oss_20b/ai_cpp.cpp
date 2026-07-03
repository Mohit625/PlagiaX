#include <iostream>
#include <deque>
#include <vector>
using namespace std;

void processStackIteration(deque<int>& stack, const vector<vector<int>>& graph, vector<bool>& visited) {
    int cur = stack.back();
    stack.pop_back();
    if (visited[cur]) {
        return;
    }
    visited[cur] = true;
    for (int neighbor : graph[cur]) {
        if (visited[neighbor]) {
            continue;
        }
        stack.push_back(neighbor);
    }
}

void processNode(int& node, const vector<vector<int>>& graph, vector<bool>& visited, int& count) {
    if (visited[node]) {
        node++;
        return;
    }
    auto dfs = [&](int start) {
        deque<int> stack;
        stack.push_back(start);
        for (; !stack.empty(); ) {
            processStackIteration(stack, graph, visited);
        }
    };
    dfs(node);
    count++;
    node++;
}

int countComponents(const vector<vector<int>>& graph, int n) {
    vector<bool> visited(n, false);
    int count = 0;
    int node = 0;
    while (node < n) {
        processNode(node, graph, visited, count);
    }
    return count;
}

int main() {
    int n = 8;
    vector<vector<int>> graph = {
        {1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}
    };
    cout << countComponents(graph, n) << endl;
    return 0;
}