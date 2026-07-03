#include <iostream>
#include <vector>
#include <deque>
using namespace std;

void bubble_sort_helper1(deque<int>& dq, int& i, int total) {
    for (int j = 0; j < total - i - 1; j++) {
        if (dq[j] > dq[j + 1]) {
            int temp = dq[j];
            dq[j] = dq[j + 1];
            dq[j + 1] = temp;
        }
    }
}

void bubble_sort_helper2(deque<int>& dq) {
    int i = 0;
    int total = dq.size();
    while (i < total) {
        bubble_sort_helper1(dq, i, total);
        i++;
    }
}

void bubble_sort(vector<int>& v) {
    deque<int> dq(v.begin(), v.end());
    bubble_sort_helper2(dq);
    v.assign(dq.begin(), dq.end());
}

void print_sorted(const vector<int>& v) {
    if (v.empty()) return;

    size_t i = 0;
    size_t total = v.size();
    while (i < total) {
        cout << v[i];
        if (i != total - 1) cout << ",";
        i++;
    }
    cout << endl;
}

int main() {
    vector<int> v = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};
    if (v.size() <= 1) return 0;

    bubble_sort(v);
    print_sorted(v);
    return 0;
}