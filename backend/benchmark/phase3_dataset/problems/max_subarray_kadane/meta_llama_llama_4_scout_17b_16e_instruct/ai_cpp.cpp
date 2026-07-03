#include <iostream>
#include <deque>
#include <algorithm>

using namespace std;

int computeCurrent(int current, int value) {
    return max(value, current + value);
}

int computeBest(int best, int current) {
    return max(best, current);
}

void processSubarray(deque<int>& data, int& best, int& current) {
    current = data.front();
    best = current;
    data.pop_front();
    while (!data.empty()) {
        current = computeCurrent(current, data.front());
        best = computeBest(best, current);
        data.pop_front();
    }
}

int maxSubarray(deque<int> data) {
    int best;
    int current;
    processSubarray(data, best, current);
    return best;
}

void readInput(deque<int>& data) {
    data = {-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};
}

void writeOutput(int result) {
    cout << result << endl;
}

int main() {
    deque<int> data;
    readInput(data);
    int result = maxSubarray(data);
    writeOutput(result);
    return 0;
}