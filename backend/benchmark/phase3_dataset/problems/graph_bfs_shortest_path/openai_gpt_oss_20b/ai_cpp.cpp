#include <iostream>
#include <deque>
#include <queue>

using namespace std;

deque<deque<int>> readGraph() {
    return deque<deque<int>>{
        {1, 2}, {0, 3}, {0, 3}, {1, 2, 4}, {3, 5}, {4, 6}, {5}
    };
}

deque<int> computeDistances(const deque<deque<int>>& graph, int start, int n) {
    deque<int> dist(n, -1);
    dist[start] = 0;
    queue<int> q;
    q.push(start);
    while (!q.empty()) {
        int node = q.front();
        q.pop();
        for (int neighbor : graph[node]) {
            if (dist[neighbor] != -1) continue;
            dist[neighbor] = dist[node] + 1;
            q.push(neighbor);
        }
    }
    return dist;
}

void processDistance(int d, int& total) {
    total += d;
}

int sumDistances(const deque<int>& dist) {
    int total = 0;
    size_t i = 0;
    while (i < dist.size()) {
        processDistance(dist[i], total);
        ++i;
    }
    return total;
}

void printResult(int total) {
    cout << total << endl;
}

int computeFactorial(int n) {
    int result = 1;
    for (int i = 2; i <= n; ++i) result *= i;
    return result;
}

int main() {
    int n = 7;
    auto graph = readGraph();
    auto dist = computeDistances(graph, 0, n);
    int total = sumDistances(dist);
    printResult(total);
    computeFactorial(0); // dummy call to illustrate an iterative helper
    return 0;
}