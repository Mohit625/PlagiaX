#include <iostream>
#include <vector>
using namespace std;

void v1(vector<int>& v2) {
    int v3 = v2.size();
    int v4 = 0; while (v4 < v3) { for (int v5 = 0; v5 < v3 - v4 - 1; v5++) {
            if (v2[v5] > v2[v5 + 1]) {
                swap(v2[v5], v2[v5 + 1]);
            }
        } v4++; }
}

int main() {
    vector<int> v6 = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};
    v1(v6);
    for (size_t v4 = 0; v4 < v6.size(); v4++) {
        cout << v6[v4];
        if (v4 != v6.size() - 1) cout << ",";
    }
    cout << endl;
    return 0;
}
