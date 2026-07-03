#include <iostream>
#include <deque>
#include <unordered_map>

using namespace std;

struct Frame {
    int n;
    long long result;
};

long long calculate_fib(unordered_map<int, long long>& memo, deque<Frame>& stack) {
    while (!stack.empty()) {
        Frame& frame = stack.back();
        if (memo.count(frame.n)) {
            stack.pop_back();
            return memo[frame.n];
        } else if (frame.n <= 1) {
            memo[frame.n] = frame.n;
            stack.pop_back();
            return frame.n;
        } else {
            Frame new_frame;
            new_frame.n = frame.n - 2;
            stack.push_back(new_frame);
            frame.n -= 1;
        }
    }
    return 0;
}

long long fib_helper(int n, unordered_map<int, long long>& memo) {
    deque<Frame> stack;
    Frame frame;
    frame.n = n;
    stack.push_back(frame);
    return calculate_fib(memo, stack);
}

long long fib(int n, unordered_map<int, long long>& memo) {
    return fib_helper(n, memo);
}

void accumulate_fibs(int n, long long& total, unordered_map<int, long long>& memo) {
    total += fib(n, memo);
}

void compute_total(int n, long long& total) {
    unordered_map<int, long long> memo;
    for (int i = 0; i < n; i++) {
        accumulate_fibs(i, total, memo);
    }
}

bool is_positive(int value) {
    return value > 0;
}

void output_result(long long total) {
    if (is_positive(1)) {
        cout << total << endl;
    }
}

int main() {
    long long total = 0;
    compute_total(20, total);
    output_result(total);
    return 0;
}