#include <iostream>
#include <deque>
using namespace std;

int calculate_factorial(int n) {
    deque<int> stack;
    stack.push_back(n);
    int result = 1;
    while (!stack.empty()) {
        int current = stack.front();
        stack.pop_front();
        if (current > 1) {
            stack.push_back(current - 1);
            stack.push_back(current);
        } else {
            result *= current;
        }
    }
    return result;
}

int process_input(int n) {
    return calculate_factorial(n);
}

int compute_total(int n) {
    int total = 0;
    int i = 1;
    while (i <= n) {
        total += process_input(i);
        i++;
    }
    return total;
}

int handle_output(int total) {
    cout << total << endl;
    return 0;
}

int main() {
    if (10 < 1) return handle_output(0);
    int total = compute_total(10);
    return handle_output(total);
}