#include <iostream>
#include <vector>
#include <queue>
using namespace std;

vector<int> v1(const vector<vector<int>>& v2, int v3, int v4) {
    vector<int> v5(v4, -1);
    v5[v3] = 0;
    queue<int> v6;
    v6.push(v3);
    while (!v6.empty()) {
        int v7 = v6.front(); v6.pop();
        for (int v8 : v2[v7]) {
            if (v5[v8] == -1) {
                v5[v8] = v5[v7] + 1;
                v6.push(v8);
            }
        }
    }
    return v5;
}

int main() {
    int v4 = 7;
    vector<vector<int>> v2 = {
        {1, 2}, {0, 3}, {0, 3}, {1, 2, 4}, {3, 5}, {4, 6}, {5}
    };
    vector<int> v5 = v1(v2, 0, v4);
    int v9 = 0;
    for (int v10 : v5) v9 += v10;
    cout << v9 << endl;
    return 0;
}
