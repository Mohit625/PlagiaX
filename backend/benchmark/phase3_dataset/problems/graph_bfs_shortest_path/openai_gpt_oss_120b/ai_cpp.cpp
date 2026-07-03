#include <iostream>
#include <vector>
#include <deque>

using namespace std;

vector<deque<int>> createGraph() {
    vector<deque<int>> g(7);
    g[0] = {1, 2};
    g[1] = {0, 3};
    g[2] = {0, 3};
    g[3] = {1, 2, 4};
    g[4] = {3, 5};
    g[5] = {4, 6};
    g[6] = {5};
    return g;
}

void expandNode(int node,
                const vector<deque<int>>& graph,
                vector<int>& dist,
                deque<int>& frontier) {
    for (int nb : graph[node]) {
        if (dist[nb] != -1) continue;
        dist[nb] = dist[node] + 1;
        frontier.push_back(nb);
    }
}

vector<int> bfsIter(const vector<deque<int>>& graph, int start) {
    int n = static_cast<int>(graph.size());
    vector<int> dist(n, -1);
    dist[start] = 0;
    deque<int> frontier;
    frontier.push_back(start);
    while (!frontier.empty()) {
        int cur = frontier.front();
        frontier.pop_front();
        expandNode(cur, graph, dist, frontier);
    }
    return dist;
}

void accumulate(int value, int& total) {
    total += value;
}

int computeSum(const vector<int>& data) {
    int sum = 0;
    size_t idx = 0;
    while (idx < data.size()) {
        accumulate(data[idx], sum);
        ++idx;
    }
    return sum;
}

int main() {
    auto graph = createGraph();
    auto dist = bfsIter(graph, 0);
    int total = computeSum(dist);
    cout << total << endl;
    return 0;
}