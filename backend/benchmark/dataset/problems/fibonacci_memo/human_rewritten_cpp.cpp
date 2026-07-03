#include <iostream>
#include <unordered_map>
using namespace std;

unordered_map<int, long long> v1;

long long v2(int v3) {
    if (v1.count(v3)) return v1[v3];
    if (v3 <= 1) return v3;
    long long v4 = v2(v3 - 1) + v2(v3 - 2);
    v1[v3] = v4;
    return v4;
}

int main() {
    long long v5 = 0;
    int v6 = 0; while (v6 < 20) { v5 += v2(v6); v6++; }
    cout << v5 << endl;
    return 0;
}
