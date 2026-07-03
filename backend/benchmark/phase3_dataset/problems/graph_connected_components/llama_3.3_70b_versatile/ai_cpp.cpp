#include <iostream>
#include <deque>
#include <unordered_map>
using namespace std;

void exploreNode(int node, const unordered_map<int, deque<int>>& graph, deque<int>& queue, unordered_map<int, bool>& visited) {
    if (visited[node]) return;
    visited[node] = true;
    for (int neighbor : graph.at(node)) {
        if (!visited[neighbor]) queue.push_back(neighbor);
    }
}

void traverseGraph(const unordered_map<int, deque<int>>& graph, unordered_map<int, bool>& visited, deque<int>& queue) {
    while (!queue.empty()) {
        int node = queue.front();
        queue.pop_front();
        exploreNode(node, graph, queue, visited);
    }
}

int countConnectedComponents(const unordered_map<int, deque<int>>& graph, int n) {
    unordered_map<int, bool> visited;
    for (int i = 0; i < n; i++) visited[i] = false;
    int count = 0;
    for (int node = 0; node < n; node++) {
        if (visited[node]) continue;
        deque<int> queue;
        queue.push_back(node);
        traverseGraph(graph, visited, queue);
        count++;
    }
    return count;
}

int main() {
    int n = 8;
    unordered_map<int, deque<int>> graph = {
        {0, {1}}, {1, {0, 2}}, {2, {1}}, {3, {4}}, {4, {3}}, {5, {6, 7}}, {6, {5}}, {7, {5}}
    };
    cout << countConnectedComponents(graph, n) << endl;
    return 0;
}