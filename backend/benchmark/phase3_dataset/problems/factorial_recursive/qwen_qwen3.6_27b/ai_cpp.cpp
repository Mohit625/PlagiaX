#include <iostream>
#include <vector>

int compute_factorial_iterative(int n) {
    std::vector<int> stack;
    std::vector<int> results;
    int current = n;
    int accumulator = 1;

    while (current > 1) {
        stack.push_back(current);
        current--;
    }

    while (!stack.empty()) {
        int val = stack.back();
        stack.pop_back();
        accumulator *= val;
    }

    return accumulator;
}

void process_single_iteration(int index, int& running_total) {
    int fact = compute_factorial_iterative(index);
    running_total += fact;
}

int main() {
    int total = 0;
    int i = 1;
    int limit = 10;

    while (i <= limit) {
        process_single_iteration(i, total);
        i++;
    }

    std::cout << total << std::endl;
    return 0;
}