#include <iostream>
#include <unordered_map>
using namespace std;

unordered_map<int, long long> memo;

long long computeFibIter(int n) {
    if (n <= 1) return n;
    if (memo.count(n)) return memo[n];
    for (int k = 2; k <= n; ++k) {
        if (!memo.count(k)) {
            memo[k] = memo[k - 1] + memo[k - 2];
        }
    }
    return memo[n];
}

void addFibToTotal(int i, long long &total) {
    total += computeFibIter(i);
}

long long computeTotal() {
    long long total = 0;
    int i = 0;
    while (i < 20) {
        addFibToTotal(i, total);
        ++i;
    }
    return total;
}

int main() {
    memo[0] = 0;
    memo[1] = 1;
    cout << computeTotal() << endl;
    return 0;
}