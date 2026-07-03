#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int v1(const vector<int>& v2) {
    int v3 = v2[0];
    int v4 = v2[0];
    size_t v5 = 1; while (v5 < v2.size()) { v4 = max(v2[v5], v4 + v2[v5]);
        v3 = max(v3, v4); v5++; }
    return v3;
}

int main() {
    vector<int> v6 = {-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};
    cout << v1(v6) << endl;
    return 0;
}
