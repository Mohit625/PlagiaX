#include <iostream>
#include <map>

std::map<int, long long> memo;

long long computeFib(int n) {
    if (memo.find(n) != memo.end()) {
        return memo[n];
    }
    if (memo.find(0) == memo.end()) memo[0] = 0;
    if (memo.find(1) == memo.end()) memo[1] = 1;
    for (int i = 2; i <= n; ++i) {
        if (memo.find(i) == memo.end()) {
            memo[i] = memo[i - 1] + memo[i - 2];
        }
    }
    return memo[n];
}

void addFibToTotal(int i, long long &total) {
    total += computeFib(i);
}

void accumulateTotal(int limit, long long &total) {
    int i = 0;
    while (i < limit) {
        addFibToTotal(i, total);
        ++i;
    }
}

void printResult(long long total) {
    std::cout << total << std::endl;
}

int main() {
    long long total = 0;
    accumulateTotal(20, total);
    printResult(total);
    return 0;
}