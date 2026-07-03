// copy

#include <iostream>

#include <vector>

using namespace std;



int binarySearch(const vector<int>& arr, int target) {

    int low = 0, high = arr.size() - 1;

    while (low <= high) {

        int mid = (low + high) / 2;

        if (arr[mid] == target) return mid;

        else if (arr[mid] < target) low = mid + 1;

        else high = mid - 1;

    }

    return -1;

}



int main() {

    vector<int> arr;

    for (int i = 0; i < 200; i += 2) arr.push_back(i);



    int targets[] = {4, 50, 198, 7, 101};

    int found = 0;

    for (int t : targets) {

        if (binarySearch(arr, t) != -1) found++;

    }

    cout << found << endl;

    return 0;

}
