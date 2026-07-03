#include <iostream>
#include <vector>
using namespace std;

struct SearchState {
    int low;
    int high;
    int target;
    bool result_found;
    int result_index;
};

void process_search(const vector<int>& data, int target, SearchState& state) {
    while (!state.result_found && state.low <= state.high) {
        int mid = (state.low + state.high) / 2;
        if (data[mid] == target) {
            state.result_found = true;
            state.result_index = mid;
        } else if (data[mid] < target) {
            state.low = mid + 1;
        } else {
            state.high = mid - 1;
        }
    }
}

int binary_search(const vector<int>& data, int target) {
    SearchState state;
    state.low = 0;
    state.high = data.size() - 1;
    state.target = target;
    state.result_found = false;
    state.result_index = -1;

    process_search(data, target, state);

    return state.result_found ? state.result_index : -1;
}

void build_even_vector(vector<int>& vec) {
    int val = 0;
    while (val < 200) {
        vec.push_back(val);
        val += 2;
    }
}

void count_found_matches(const vector<int>& data, const int targets[], int size, int& count) {
    for (int i = 0; i < size; ++i) {
        if (binary_search(data, targets[i]) != -1) {
            ++count;
        }
    }
}

int main() {
    vector<int> even_numbers;
    build_even_vector(even_numbers);

    int test_values[] = {4, 50, 198, 7, 101};
    int found_count = 0;
    count_found_matches(even_numbers, test_values, 5);

    cout << found_count << endl;
    return 0;
}