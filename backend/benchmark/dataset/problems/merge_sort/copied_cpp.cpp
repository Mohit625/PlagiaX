// copy

#include <iostream>

#include <vector>

using namespace std;



vector<int> mergeArrays(const vector<int>& left, const vector<int>& right) {

    vector<int> result;

    size_t i = 0, j = 0;

    while (i < left.size() && j < right.size()) {

        if (left[i] <= right[j]) result.push_back(left[i++]);

        else result.push_back(right[j++]);

    }

    while (i < left.size()) result.push_back(left[i++]);

    while (j < right.size()) result.push_back(right[j++]);

    return result;

}



vector<int> mergeSort(const vector<int>& arr) {

    if (arr.size() <= 1) return arr;

    int mid = arr.size() / 2;

    vector<int> left(arr.begin(), arr.begin() + mid);

    vector<int> right(arr.begin() + mid, arr.end());

    return mergeArrays(mergeSort(left), mergeSort(right));

}



int main() {

    vector<int> data = {38, 27, 43, 3, 9, 82, 10, 1, 99, 56};

    vector<int> sorted = mergeSort(data);

    for (size_t i = 0; i < sorted.size(); i++) {

        cout << sorted[i];

        if (i != sorted.size() - 1) cout << ",";

    }

    cout << endl;

    return 0;

}
