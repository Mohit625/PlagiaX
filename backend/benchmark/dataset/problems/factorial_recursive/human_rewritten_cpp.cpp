#include <iostream>
using namespace std;

int v1(int v2) {
    if (v2 <= 1) return 1;
    return v2 * v1(v2 - 1);
}

int main() {
    int v3 = 0;
    int v4 = 1; while (v4 <= 10) { v3 += v1(v4); v4++; }
    cout << v3 << endl;
    return 0;
}
