#include <iostream>
#include <deque>
#include <vector>
#include <utility>

void addElement(std::deque<int>& container, int value) {
    container.push_back(value);
}

void populateContainer(std::deque<int>& container) {
    int i = 0;
    while (i < 200) {
        addElement(container, i);
        i += 2;
    }
}

int binarySearchIterative(const std::deque<int>& arr, int target) {
    std::vector<std::pair<int, int>> stk;
    stk.emplace_back(0, static_cast<int>(arr.size()) - 1);
    while (!stk.empty()) {
        auto [low, high] = stk.back();
        stk.pop_back();
        while (low <= high) {
            int mid = (low + high) / 2;
            if (arr[mid] != target) {
                if (arr[mid] < target) {
                    low = mid + 1;
                } else {
                    high = mid - 1;
                }
                continue;
            }
            return mid;
        }
    }
    return -1;
}

int processTarget(const std::deque<int>& arr, int t) {
    return binarySearchIterative(arr, t);
}

void countFound(const std::deque<int>& arr, const int* targets, std::size_t count, int& found) {
    std::size_t idx = 0;
    while (idx < count) {
        int t = targets[idx];
        if (processTarget(arr, t) == -1) {
            ++idx;
            continue;
        }
        ++found;
        ++idx;
    }
}

int main() {
    std::deque<int> arr;
    populateContainer(arr);
    const int targets[] = {4, 50, 198, 7, 101};
    int found = 0;
    countFound(arr, targets, sizeof(targets) / sizeof(targets[0]), found);
    std::cout << found << std::endl;
    return 0;
}