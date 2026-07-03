#include <iostream>
#include <deque>

using namespace std;

int calculate_factorial(int n) {
    int result = 1;
    while (n > 1) {
        result *= n;
        n--;
    }
    return result;
}

int compute_sum(int n, int (*func)(int)) {
    int total = 0;
    for (int i = 1; i <= n; i++) {
        total += func(i);
    }
    return total;
}

int compute_factorial_sum_iterative(int n) {
    int total = 0;
    deque<pair<int, int>> stack;
    stack.push_back({n, 1});
    while (!stack.empty()) {
        auto [current_n, current_multiplier] = stack.front();
        stack.pop_front();
        if (current_n <= 1) {
            total += current_multiplier;
        } else {
            stack.push_back({current_n - 1, current_multiplier * current_n});
        }
    }
    return total;
}

int guarded_compute_factorial_sum(int n) {
    if (n < 1) return 0;
    return compute_sum(n, calculate_factorial);
}

int guarded_compute_factorial_sum_iterative(int n) {
    if (n < 1) return 0;
    return compute_sum(n, [](int i){ 
        int result = 1; 
        while (i > 1) { 
            result *= i; 
            i--; 
        } 
        return result; 
    });
}

int main() {
    int n = 10;
    cout << guarded_compute_factorial_sum_iterative(n) << endl;
    return 0;
}