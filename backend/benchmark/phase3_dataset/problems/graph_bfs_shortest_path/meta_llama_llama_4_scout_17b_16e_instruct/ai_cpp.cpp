#include <iostream>
#include <vector>
#include <deque>
#include <unordered_map>
using namespace std;

void processNode(int node, const vector<vector<int>>& graph, vector<int>& dist, deque<int>& stack) {
    for (int neighbor : graph[node]) {
        if (dist[neighbor] == -1) {
            dist[neighbor] = dist[node] + 1;
            stack.push_back(neighbor);
        }
    }
}

vector<int> bfs(const vector<vector<int>>& graph, int start, int n) {
    vector<int> dist(n, -1);
    dist[start] = 0;
    deque<int> stack;
    stack.push_back(start);
    while (!stack.empty()) {
        int node = stack.front(); 
        stack.pop_front();
        processNode(node, graph, dist, stack);
    }
    return dist;
}

int calculateTotalDistance(const vector<int>& dist) {
    int total = 0;
    for (int d : dist) total += d;
    return total;
}

void printResult(int total) {
    cout << total << endl;
}

int main() {
    int n = 7;
    vector<vector<int>> graph = {
        {1, 2}, {0, 3}, {0, 3}, {1, 2, 4}, {3, 5}, {4, 6}, {5}
    };
    vector<int> dist = bfs(graph, 0, n);
    int total = calculateTotalDistance(dist);
    printResult(total);
    return 0;
}