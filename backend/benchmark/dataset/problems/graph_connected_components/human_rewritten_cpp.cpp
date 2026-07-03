#include <iostream>
#include <vector>
using namespace std;

void v1(int v2, const vector<vector<int>>& v3, vector<bool>& v4) {
    vector<int> v5;
    v5.push_back(v2);
    while (!v5.empty()) {
        int v6 = v5.back();
        v5.pop_back();
        if (v4[v6]) continue;
        v4[v6] = true;
        for (int v7 : v3[v6]) {
            if (!v4[v7]) v5.push_back(v7);
        }
    }
}

int v8(const vector<vector<int>>& v3, int v9) {
    vector<bool> v4(v9, false);
    int v10 = 0;
    int v11 = 0; while (v11 < v9) { if (!v4[v11]) {
            v1(v11, v3, v4);
            v10++;
        } v11++; }
    return v10;
}

int main() {
    int v9 = 8;
    vector<vector<int>> v3 = {
        {1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}
    };
    cout << v8(v3, v9) << endl;
    return 0;
}
