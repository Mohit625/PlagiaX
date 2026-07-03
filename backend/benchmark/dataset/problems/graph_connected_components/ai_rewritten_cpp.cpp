#include <iostream>
#include <vector>
#include <deque>
using namespace std;

void processNode(int node, const vector<vector<int>>& graph, vector<bool>& visited) {
    deque<int> traversalStack;
    traversalStack.push_back(node);
    vector<bool> nodeVisited = visited;

    while (!traversalStack.empty()) {
        int current = traversalStack.back();
        traversalStack.pop_back();

        if (nodeVisited[current]) continue;
        nodeVisited[current] = true;

        for (int neighbor : graph[current]) {
            if (!nodeVisited[neighbor]) {
                traversalStack.push_back(neighbor);
            }
        }
    }

    visited = nodeVisited;
}

int countConnectedComponents(const vector<vector<int>>& graph, int nodeCount) {
    vector<bool> visited(nodeCount, false);
    int componentCount = 0;
    int index = 0;

    while (index < nodeCount) {
        if (!visited[index]) {
            processNode(index, graph, visited);
            componentCount++;
        }
        index++;
    }

    return componentCount;
}

int main() {
    int nodeCount = 8;
    vector<vector<int>> graph = {
        {1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}
    };
    cout << countConnectedComponents(graph, nodeCount) << endl;
    return 0;
}