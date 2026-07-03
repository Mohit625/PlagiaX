#include <iostream>
#include <deque>
using namespace std;

deque<int> p0(const deque<int>& p1) {
    deque<int> p2(p1.size() + 1, 0);
    size_t p3 = 0;
    while (p3 < p1.size()) {
        p2[p3 + 1] = p2[p3] + p1[p3];
        p3++;
    }
    return p2;
}

int p4(deque<int> p5, int p6, int p7) {
    return p5[p7 + 1] - p5[p6];
}

void p8(deque<int> p5, int p9[4][2], int& p10) {
    for (int i = 0; i < 4; ++i) {
        p10 += p4(p5, p9[i][0], p9[i][1]);
    }
}

int main() {
    deque<int> p11 = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};
    deque<int> p5 = p0(p11);
    int p9[4][2] = {{0, 3}, {2, 6}, {0, 9}, {5, 5}};
    int p10 = 0;
    p8(p5, p9, p10);
    cout << p10 << endl;
    return 0;
}