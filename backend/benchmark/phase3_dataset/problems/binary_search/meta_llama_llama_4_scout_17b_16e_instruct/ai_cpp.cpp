#include <iostream>
#include <deque>
#include <functional>

int linearSearch(const std::deque<int>& arr, int target) {
    for (size_t i = 0; i < arr.size(); ++i) {
        if (arr[i] == target) return i;
    }
    return -1;
}

int prepareArray(std::deque<int>& arr, int size) {
    arr.clear();
    for (int i = 0; i < size; i += 2) arr.push_back(i);
    return size;
}

int countTargets(const std::deque<int>& arr, int targets[], int size) {
    int found = 0;
    for (int i = 0; i < size; ++i) {
        if (linearSearch(arr, targets[i]) != -1) found++;
    }
    return found;
}

void outputResult(int result) {
    std::cout << result << std::endl;
}

int main() {
    std::deque<int> arr;
    prepareArray(arr, 200);

    int targets[] = {4, 50, 198, 7, 101};
    int result = countTargets(arr, targets, 5);
    outputResult(result);
    return 0;
}