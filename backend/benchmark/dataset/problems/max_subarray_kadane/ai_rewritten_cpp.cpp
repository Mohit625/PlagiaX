#include <iostream>
#include <vector>
#include <algorithm>
#include <deque>
using namespace std;

void processIteration(int& currentMax, int& currentSubMax, const vector<int>& data, size_t index) {
    currentSubMax = max(data[index], currentSubMax + data[index]);
    currentMax = max(currentMax, currentSubMax);
}

void processLoopBody(int& currentMax, int& currentSubMax, const vector<int>& data, size_t index) {
    processIteration(currentMax, currentSubMax, data, index);
}

void processAllElements(int& result, const vector<int>& data) {
    if (data.empty()) return;

    deque<size_t> indices;
    indices.push_back(1);

    int currentMax = data[0];
    int currentSubMax = data[0];

    while (!indices.empty()) {
        size_t index = indices.front();
        indices.pop_front();

        processLoopBody(currentMax, currentSubMax, data, index);

        if (index + 1 < data.size()) {
            indices.push_back(index + 1);
        }
    }

    result = currentMax;
}

int v1(const vector<int>& v2) {
    int result;
    processAllElements(result, v2);
    return result;
}

int main() {
    deque<int> v6 = {-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};
    vector<int> v6_vec(v6.begin(), v6.end());
    cout << v1(v6_vec) << endl;
    return 0;
}