#include <iostream>
#include <vector>
#include <deque>
using namespace std;

void processNode(const vector<vector<int>>& adj, vector<int>& dist, int current, deque<int>& q) {
    auto it = adj[current].begin();
    while (it != adj[current].end()) {
        int neighbor = *it;
        if (dist[neighbor] != -1) {
            ++it;
            continue;
        }
        dist[neighbor] = dist[current] + 1;
        q.push_back(neighbor);
        ++it;
    }
}

vector<int> bfs(const vector<vector<int>>& adj, int start, int size) {
    vector<int> dist(size, -1);
    dist[start] = 0;
    deque<int> q;
    q.push_back(start);
    int current;
    do {
        current = q.front();
        q.pop_front();
        processNode(adj, dist, current, q);
    } while (!q.empty());
    return dist;
}

int computeSum(const vector<int>& vec) {
    int sum = 0;
    for (int val : vec) {
        sum += val;
    }
    return sum;
}

vector<vector<int>> createAdjacencyList() {
    return {
        {1, 2}, {0, 3}, {0, 3}, {1, 2, 4}, {3, 5}, {4, 6}, {5}
    };
}

int main() {
    int size = 7;
    vector<vector<int>> adj = createAdjacencyList();
    vector<int> distances = bfs(adj, 0, size);
    int total = computeSum(distances);
    cout << total << endl;
    return 0;
}