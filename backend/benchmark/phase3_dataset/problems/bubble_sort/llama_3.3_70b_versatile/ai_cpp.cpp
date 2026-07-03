#include <iostream>
#include <deque>
using namespace std;

void swapElements(deque<int>& arr, int i) {
    int temp = arr[i];
    arr[i] = arr[i + 1];
    arr[i + 1] = temp;
}

bool shouldSwap(deque<int>& arr, int i) {
    return arr[i] > arr[i + 1];
}

void innerLoop(deque<int>& arr, int n, int i) {
    for (int j = 0; j < n - i - 1; j++) {
        if (shouldSwap(arr, j)) {
            swapElements(arr, j);
        }
    }
}

void bubbleSort(deque<int>& arr) {
    int n = arr.size();
    for (int i = 0; i < n; i++) {
        innerLoop(arr, n, i);
    }
}

void printArray(deque<int>& arr) {
    for (size_t i = 0; i < arr.size(); i++) {
        cout << arr[i];
        if (i != arr.size() - 1) cout << ",";
    }
    cout << endl;
}

int main() {
    deque<int> data = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};
    bubbleSort(data);
    printArray(data);
    return 0;
}