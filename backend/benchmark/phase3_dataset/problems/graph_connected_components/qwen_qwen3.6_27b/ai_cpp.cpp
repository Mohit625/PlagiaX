#include <iostream>
#include <deque>
#include <vector>

using namespace std;

void processNeighbor(int neighbor, const vector<vector<int>>& graph, vector<bool>& visited, vector<int>& stack) {
    if (!visited[neighbor]) {
        stack.push_back(neighbor);
    }
}

void iterateNeighbors(const vector<int>& adjacencyList, const vector<vector<int>>& graph, vector<bool>& visited, vector<int>& stack) {
    for (int i = 0; i < static_cast<int>(adjacencyList.size()); ++i) {
        processNeighbor(adjacencyList[i], graph, visited, stack);
    }
}

void executeTraversal(int startNode, const vector<vector<int>>& graph, vector<bool>& visited) {
    vector<int> stack;
    stack.push_back(startNode);

    while (!stack.empty()) {
        int current = stack.back();
        stack.pop_back();

        if (visited[current]) {
            continue;
        }

        visited[current] = true;
        iterateNeighbors(graph[current], graph, visited, stack);
    }
}

int calculateComponents(const vector<vector<int>>& graph, int nodeCount) {
    vector<bool> visited(nodeCount, false);
    int componentCount = 0;
    int currentNode = 0;

    while (currentNode < nodeCount) {
        if (visited[currentNode]) {
            currentNode++;
            continue;
        }

        executeTraversal(currentNode, graph, visited);
        componentCount++;
        currentNode++;
    }

    return componentCount;
}

int main() {
    int n = 8;
    vector<vector<int>> graph = {
        {1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}
    };
    cout << calculateComponents(graph, n) << endl;
    return 0;
}