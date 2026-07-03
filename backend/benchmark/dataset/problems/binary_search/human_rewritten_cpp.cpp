#include <iostream>
#include <vector>
using namespace std;

int v1(const vector<int>& v2, int v3) {
    int v4 = 0, v5 = v2.size() - 1;
    while (v4 <= v5) {
        int v6 = (v4 + v5) / 2;
        if (v2[v6] == v3) return v6;
        else if (v2[v6] < v3) v4 = v6 + 1;
        else v5 = v6 - 1;
    }
    return -1;
}

int main() {
    vector<int> v2;
    int v7 = 0; while (v7 < 200) { v2.push_back(v7); v7 += 2; }

    int v8[] = {4, 50, 198, 7, 101};
    int v9 = 0;
    for (int v10 : v8) {
        if (v1(v2, v10) != -1) v9++;
    }
    cout << v9 << endl;
    return 0;
}
