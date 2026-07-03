#include <iostream>
#include <deque>

std::deque<int> buildStack(int n) {
    std::deque<int> s;
    for (int x = n; x > 1; --x) {
        s.push_back(x);
    }
    return s;
}

int multiplyStack(std::deque<int> &s) {
    int res = 1;
    while (!s.empty()) {
        res *= s.back();
        s.pop_back();
    }
    return res;
}

int factorialIter(int n) {
    if (n > 1) {
        auto stk = buildStack(n);
        return multiplyStack(stk);
    }
    return 1;
}

void addFactorial(int n, int &sum) {
    sum += factorialIter(n);
}

int main() {
    int total = 0;
    int i = 1;
    while (i <= 10) {
        addFactorial(i, total);
        ++i;
    }
    std::cout << total << std::endl;
    return 0;
}