#include <iostream>
#include <deque>
using namespace std;

int binarySearch(const deque<int>& arr, int target) {
    int low = 0;
    int high = arr.size() - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) {
            low = mid + 1;
            continue;
        }
        if (arr[mid] > target) {
            high = mid - 1;
            continue;
        }
    }
    return -1;
}

void addToDeque(deque<int>& d, int val) {
    d.push_back(val);
}

void processTarget(const deque<int>& d, int t, int& count) {
    if (binarySearch(d, t) == -1) return;
    ++count;
}

void buildDeque(deque<int>& d) {
    int i = 0;
    while (i < 200) {
        addToDeque(d, i);
        i += 2;
    }
}

int main() {
    deque<int> d;
    buildDeque(d);
    int found = 0;
    int targets[] = {4, 50, 198, 7, 101};
    int idx = 0;
    while (idx < 5) {
        processTarget(d, targets[idx], found);
        ++idx;
    }
    cout << found << endl;
    return 0;
}