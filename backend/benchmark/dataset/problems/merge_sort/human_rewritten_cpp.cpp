#include <iostream>
#include <vector>
using namespace std;

vector<int> v1(const vector<int>& v2, const vector<int>& v3) {
    vector<int> v4;
    size_t v5 = 0, v6 = 0;
    while (v5 < v2.size() && v6 < v3.size()) {
        if (v2[v5] <= v3[v6]) v4.push_back(v2[v5++]);
        else v4.push_back(v3[v6++]);
    }
    while (v5 < v2.size()) v4.push_back(v2[v5++]);
    while (v6 < v3.size()) v4.push_back(v3[v6++]);
    return v4;
}

vector<int> v7(const vector<int>& v8) {
    if (v8.size() <= 1) return v8;
    int v9 = v8.size() / 2;
    vector<int> v2(v8.begin(), v8.begin() + v9);
    vector<int> v3(v8.begin() + v9, v8.end());
    return v1(v7(v2), v7(v3));
}

int main() {
    vector<int> v10 = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};
    vector<int> v11 = v7(v10);
    size_t v5 = 0; while (v5 < v11.size()) { cout << v11[v5];
        if (v5 != v11.size() - 1) cout << ","; v5++; }
    cout << endl;
    return 0;
}
