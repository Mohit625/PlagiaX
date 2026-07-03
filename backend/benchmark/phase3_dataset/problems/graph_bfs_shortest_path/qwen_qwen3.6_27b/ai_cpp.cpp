#include <iostream>
#include <vector>
#include <deque>

using namespace std;

void initialize_distances(vector<int>& dist, int n, int start) {
    dist.assign(n, -1);
    dist[start] = 0;
}

void enqueue_start(deque<int>& q, int start) {
    q.push_back(start);
}

bool process_neighbors(const vector<vector<int>>& graph, int node, const vector<int>& dist, deque<int>& q) {
    bool added = false;
    for (size_t i = 0; i < graph[node].size(); ++i) {
        int neighbor = graph[node][i];
        if (dist[neighbor] != -1) {
            continue;
        }
        dist[neighbor] = dist[node] + 1;
        q.push_back(neighbor);
        added = true;
    }
    return added;
}

vector<int> compute_bfs_distances(const vector<vector<int>>& graph, int start, int n) {
    vector<int> dist;
    initialize_distances(dist, n, start);

    deque<int> q;
    enqueue_start(q, start);

    while (!q.empty()) {
        int node = q.front();
        q.pop_front();
        process_neighbors(graph, node, dist, q);
    }

    return dist;
}

int calculate_total_distance(const vector<int>& dist) {
    int total = 0;
    for (size_t i = 0; i < dist.size(); ++i) {
        total += dist[i];
    }
    return total;
}

void print_result(int total) {
    cout << total << endl;
}

int main() {
    int n = 7;
    vector<vector<int>> graph;
    graph.resize(n);
    graph[0] = {1, 2};
    graph[1] = {0, 3};
    graph[2] = {0, 3};
    graph[3] = {1, 2, 4};
    graph[4] = {3, 5};
    graph[5] = {4, 6};
    graph[6] = {5};

    vector<int> dist = compute_bfs_distances(graph, 0, n);
    int total = calculate_total_distance(dist);
    print_result(total);

    return 0;
}