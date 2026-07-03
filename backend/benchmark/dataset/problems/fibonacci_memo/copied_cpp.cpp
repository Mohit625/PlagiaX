// copy

#include <iostream>

#include <unordered_map>

using namespace std;



unordered_map<int, long long> memo;



long long fib(int n) {

    if (memo.count(n)) return memo[n];

    if (n <= 1) return n;

    long long result = fib(n - 1) + fib(n - 2);

    memo[n] = result;

    return result;

}



int main() {

    long long total = 0;

    for (int i = 0; i < 20; i++) {

        total += fib(i);

    }

    cout << total << endl;

    return 0;

}
