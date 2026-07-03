// copy

#include <iostream>

#include <vector>

using namespace std;



void dfs(int start, const vector<vector<int>>& graph, vector<bool>& visited) {

    vector<int> stack;

    stack.push_back(start);

    while (!stack.empty()) {

        int cur = stack.back();

        stack.pop_back();

        if (visited[cur]) continue;

        visited[cur] = true;

        for (int neighbor : graph[cur]) {

            if (!visited[neighbor]) stack.push_back(neighbor);

        }

    }

}



int countComponents(const vector<vector<int>>& graph, int n) {

    vector<bool> visited(n, false);

    int count = 0;

    for (int node = 0; node < n; node++) {

        if (!visited[node]) {

            dfs(node, graph, visited);

            count++;

        }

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
