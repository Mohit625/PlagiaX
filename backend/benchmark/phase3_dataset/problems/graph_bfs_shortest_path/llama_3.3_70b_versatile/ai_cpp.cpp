#include <iostream>
#include <deque>
#include <unordered_map>
using namespace std;

void initializeDistance(unordered_map<int, int>& dist, int n) {
    for (int i = 0; i < n; i++) {
        dist[i] = -1;
    }
}

void setStartNode(unordered_map<int, int>& dist, int start) {
    dist[start] = 0;
}

void processNeighbors(unordered_map<int, int>& dist, const unordered_map<int, vector<int>>& graph, deque<int>& q, int node) {
    for (int neighbor : graph.at(node)) {
        if (dist[neighbor] == -1) {
            dist[neighbor] = dist[node] + 1;
            q.push_back(neighbor);
        }
    }
}

void bfs(const unordered_map<int, vector<int>>& graph, int start, int n, unordered_map<int, int>& dist) {
    deque<int> q;
    q.push_back(start);
    while (!q.empty()) {
        int node = q.front(); q.pop_front();
        processNeighbors(dist, graph, q, node);
    }
}

int calculateTotal(const unordered_map<int, int>& dist) {
    int total = 0;
    for (const auto& pair : dist) {
        total += pair.second;
    }
    return total;
}

int main() {
    int n = 7;
    unordered_map<int, vector<int>> graph = {
        {0, {1, 2}}, {1, {0, 3}}, {2, {0, 3}}, {3, {1, 2, 4}}, {4, {3, 5}}, {5, {4, 6}}, {6, {5}}
    };
    unordered_map<int, int> dist;
    initializeDistance(dist, n);
    setStartNode(dist, 0);
    bfs(graph, 0, n, dist);
    int total = calculateTotal(dist);
    cout << total << endl;
    return 0;
}