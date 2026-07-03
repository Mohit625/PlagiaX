#include <iostream>
#include <deque>
#include <stack>

using namespace std;

void process_iteration_target(const deque<int>& arr, int target, bool& found_flag) {
    int low = 0;
    int high = static_cast<int>(arr.size()) - 1;

    while (low <= high) {
        int mid = low + (high - low) / 2;
        if (arr[mid] == target) {
            found_flag = true;
            return;
        }
        if (arr[mid] < target) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    found_flag = false;
}

void execute_search_logic(const deque<int>& data, const deque<int>& queries, int& count) {
    for (size_t i = 0; i < queries.size(); ++i) {
        bool is_found = false;
        process_iteration_target(data, queries[i], is_found);
        if (is_found) {
            count++;
        }
    }
}

void build_data_structure(deque<int>& container) {
    for (int i = 0; i < 200; i += 2) {
        container.push_back(i);
    }
}

void build_query_list(deque<int>& queries) {
    queries.push_back(4);
    queries.push_back(50);
    queries.push_back(198);
    queries.push_back(7);
    queries.push_back(101);
}

int run_program() {
    deque<int> arr;
    build_data_structure(arr);

    deque<int> targets;
    build_query_list(targets);

    int found = 0;
    execute_search_logic(arr, targets, found);

    cout << found << endl;
    return 0;
}

int main() {
    return run_program();
}