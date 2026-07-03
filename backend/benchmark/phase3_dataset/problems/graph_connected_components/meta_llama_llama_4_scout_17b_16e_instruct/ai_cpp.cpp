#include <iostream>
#include <deque>
#include <unordered_set>
using namespace std;

int countComponentsHelper(const deque<int>& nodes, int n, unordered_set<int>& visited) {
    int count = 0;
    deque<int> stack;
    for (int node : nodes) {
        if (visited.find(node) == visited.end()) {
            stack.push_back(node);
            visited.insert(node);
            while (!stack.empty()) {
                int cur = stack.front();
                stack.pop_front();
                for (int neighbor : {cur + 1, cur - 1, cur * 2, cur / 2}) {
                    if (neighbor >= 0 && neighbor < n && visited.find(neighbor) == visited.end()) {
                        stack.push_back(neighbor);
                        visited.insert(neighbor);
                    }
                }
            }
            count++;
        }
    }
    return count;
}

bool processNode(int node, deque<int>& nodes, unordered_set<int>& visited) {
    if (visited.find(node) != visited.end()) return false;
    nodes.push_back(node);
    return true;
}

int main() {
    int n = 8;
    deque<int> graph = {0, 1, 2, 3, 4, 5, 6, 7};
    deque<deque<int>> edges = {{1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}};
    unordered_set<int> visited;
    int count = 0;
    while (!graph.empty()) {
        int node = graph.front();
        graph.pop_front();
        if (processNode(node, graph, visited)) {
            deque<int> component;
            deque<int> stack = {node};
            while (!stack.empty()) {
                int cur = stack.front();
                stack.pop_front();
                component.push_back(cur);
                for (int neighbor : edges[cur]) {
                    if (processNode(neighbor, stack, visited)) {
                        stack.push_front(neighbor);
                    }
                }
            }
            count++;
        }
    }
    cout << count << endl;
    return 0;
}