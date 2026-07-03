#include <iostream>
#include <vector>
#include <algorithm>
#include <deque>
using namespace std;

// Helper function for inner loop body
void processInnerLoop(int& v7, int& v8, const vector<int>& v2, const vector<int>& v3, int v4, vector<vector<int>>& v6) {
    v6[v7][v8] = v6[v7 - 1][v8];
    if (v2[v7 - 1] <= v8) {
        int v9 = v6[v7 - 1][v8 - v2[v7 - 1]] + v3[v7 - 1];
        v6[v7][v8] = max(v6[v7][v8], v9);
    }
}

// Helper function for outer loop body
void processOuterLoop(int& v7, const vector<int>& v2, const vector<int>& v3, int v4, vector<vector<int>>& v6) {
    for (int v8 = 0; v8 <= v4; v8++) {
        processInnerLoop(v7, v8, v2, v3, v4, v6);
    }
}

// Iterative version of the recursive function
int v1(const vector<int>& v2, const vector<int>& v3, int v4) {
    int v5 = v2.size();
    vector<vector<int>> v6(v5 + 1, vector<int>(v4 + 1, 0));
    
    int v7 = 1;
    while (v7 <= v5) {
        processOuterLoop(v7, v2, v3, v4, v6);
        v7++;
    }
    
    return v6[v5][v4];
}

// Input and output handling
void runSolution() {
    deque<int> v2 = {2, 3, 4, 5, 9};
    deque<int> v3 = {3, 4, 5, 8, 10};
    int v4 = 20;
    
    cout << v1(vector<int>(v2.begin(), v2.end()), vector<int>(v3.begin(), v3.end()), v4) << endl;
}

int main() {
    runSolution();
    return 0;
}