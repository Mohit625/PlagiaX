// copy

#include <iostream>

#include <vector>

#include <queue>

using namespace std;



vector<int> bfs(const vector<vector<int>>& graph, int start, int n) {

    vector<int> dist(n, -1);

    dist[start] = 0;

    queue<int> q;

    q.push(start);

    while (!q.empty()) {

        int node = q.front(); q.pop();

        for (int neighbor : graph[node]) {

            if (dist[neighbor] == -1) {

                dist[neighbor] = dist[node] + 1;

                q.push(neighbor);

            }

        }

    }

    return dist;

}



int main() {

    int n = 7;

    vector<vector<int>> graph = {

        {1, 2}, {0, 3}, {0, 3}, {1, 2, 4}, {3, 5}, {4, 6}, {5}

    };

    vector<int> dist = bfs(graph, 0, n);

    int total = 0;

    for (int d : dist) total += d;

    cout << total << endl;

    return 0;

}
