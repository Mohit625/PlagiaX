#include <iostream>
#include <deque>
using namespace std;

bool isTargetFound(const deque<int>& arr, int target, int& low, int& high) {
    if (low > high) return false;
    int mid = (low + high) / 2;
    if (arr[mid] == target) return true;
    else if (arr[mid] < target) {
        low = mid + 1;
        return isTargetFound(arr, target, low, high);
    } else {
        high = mid - 1;
        return isTargetFound(arr, target, low, high);
    }
}

bool isTargetFoundIterative(const deque<int>& arr, int target) {
    int low = 0, high = arr.size() - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (arr[mid] == target) return true;
        else if (arr[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return false;
}

void searchTargetIterative(const deque<int>& arr, int target, bool& found) {
    found = isTargetFoundIterative(arr, target);
}

void handleTargets(const deque<int>& arr, int targets[], int size, int& found) {
    for (int i = 0; i < size; i++) {
        bool targetFound = false;
        searchTargetIterative(arr, targets[i], targetFound);
        if (targetFound) found++;
    }
}

void populateArray(deque<int>& arr) {
    for (int i = 0; i < 200; i += 2) arr.push_back(i);
}

int main() {
    deque<int> arr;
    populateArray(arr);

    int targets[] = {4, 50, 198, 7, 101};
    int found = 0;
    handleTargets(arr, targets, 5, found);
    cout << found << endl;
    return 0;
}