#include <iostream>
#include <deque>
#include <unordered_map>
using namespace std;

class FibonacciCalculator {
public:
    FibonacciCalculator() : memo(), stack(), queue() {}

    void calculateFibonacci(int n) {
        if (n <= 1) {
            memo[n] = n;
            return;
        }

        if (memo.count(n)) return;

        stack.push(n);
        while (!stack.empty()) {
            int current = stack.top();
            stack.pop();

            if (current <= 1) {
                memo[current] = current;
                continue;
            }

            if (!memo.count(current - 1)) {
                stack.push(current);
                queue.push(current - 1);
            }

            if (!memo.count(current - 2)) {
                stack.push(current);
                queue.push(current - 2);
            }

            if (memo.count(current - 1) && memo.count(current - 2)) {
                memo[current] = memo[current - 1] + memo[current - 2];
            }
        }
    }

    long long getFibonacci(int n) {
        if (!memo.count(n)) {
            calculateFibonacci(n);
        }
        return memo[n];
    }

private:
    unordered_map<int, long long> memo;
    deque<int> stack;
    deque<int> queue;
};

long long calculateTotal(int n) {
    FibonacciCalculator calculator;
    long long total = 0;
    for (int i = 0; i <= n; i++) {
        total += calculator.getFibonacci(i);
    }
    return total;
}

int main() {
    long long total = calculateTotal(19);
    cout << total << endl;
    return 0;
}