#include <iostream>
#include <vector>
using namespace std;

vector<int> v1(const vector<int>& v2) {
    vector<int> v3(v2.size() + 1, 0);
    size_t v4 = 0; while (v4 < v2.size()) { v3[v4 + 1] = v3[v4] + v2[v4]; v4++; }
    return v3;
}

int v5(const vector<int>& v3, int v6, int v7) {
    return v3[v7 + 1] - v3[v6];
}

int main() {
    vector<int> v8 = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    vector<int> v3 = v1(v8);
    int v9[4][2] = {{0, 3}, {2, 6}, {0, 9}, {5, 5}};
    int v10 = 0;
    for (auto& v11 : v9) {
        v10 += v5(v3, v11[0], v11[1]);
    }
    cout << v10 << endl;
    return 0;
}
