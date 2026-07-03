#include <iostream>
#include <deque>
using namespace std;

int compute_product(deque<int> &st) {
    int res = 1;
    while (!st.empty()) {
        res *= st.back();
        st.pop_back();
    }
    return res;
}

int factorial_iter(int n) {
    if (n > 1) {
        deque<int> st;
        while (n > 1) {
            st.push_back(n);
            --n;
        }
        return compute_product(st);
    } else {
        return 1;
    }
}

void process_iteration(int i, int &total) {
    total += factorial_iter(i);
}

int main() {
    int total = 0;
    int i = 1;
    while (i <= 10) {
        process_iteration(i, total);
        ++i;
    }
    cout << total << '\n';
    return 0;
}