#include <iostream>
#include <vector>
#include <unordered_map>

using namespace std;

unordered_map<int, long long> cache;

long long compute_fib_iterative(int n) {
    if (n <= 1) return n;
    if (cache.count(n)) return cache[n];

    vector<int> stack;
    stack.push_back(n);

    while (!stack.empty()) {
        int current = stack.back();
        stack.pop_back();

        if (current <= 1) {
            cache[current] = current;
            continue;
        }

        if (cache.count(current)) {
            continue;
        }

        if (!cache.count(current - 1)) {
            stack.push_back(current);
            stack.push_back(current - 1);
            continue;
        }

        if (!cache.count(current - 2)) {
            stack.push_back(current);
            stack.push_back(current - 2);
            continue;
        }

        cache[current] = cache[current - 1] + cache[current - 2];
    }

    return cache[n];
}

long long get_fib_value(int n) {
    return compute_fib_iterative(n);
}

void accumulate_sum(long long &total, int n) {
    total += get_fib_value(n);
}

int main() {
    long long total = 0;
    int i = 0;
    while (i < 20) {
        accumulate_sum(total, i);
        i++;
    }
    cout << total << endl;
    return 0;
}