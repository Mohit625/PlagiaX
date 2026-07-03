#include <iostream>
#include <deque>
#include <algorithm>
using namespace std;

pair<int, int> kadane_step(int val, int cur, int best) {
    int new_cur = max(val, cur + val);
    int new_best = max(best, new_cur);
    return {new_cur, new_best};
}

deque<int> fetch_data() {
    return {-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};
}

int max_subarray(const deque<int>& arr) {
    int best = arr.front();
    int cur = arr.front();
    size_t i = 1;
    while (i < arr.size()) {
        auto res = kadane_step(arr[i], cur, best);
        cur = res.first;
        best = res.second;
        ++i;
    }
    return best;
}

void output(int value) {
    cout << value << endl;
}

int main() {
    deque<int> data = fetch_data();
    int result = max_subarray(data);
    output(result);
    return 0;
}