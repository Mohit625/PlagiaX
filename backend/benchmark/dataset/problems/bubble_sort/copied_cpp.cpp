// copy

#include <iostream>

#include <vector>

using namespace std;



void bubbleSort(vector<int>& arr) {

    int n = arr.size();

    for (int i = 0; i < n; i++) {

        for (int j = 0; j < n - i - 1; j++) {

            if (arr[j] > arr[j + 1]) {

                swap(arr[j], arr[j + 1]);

            }

        }

    }

}



int main() {

    vector<int> data = {64, 34, 25, 12, 22, 11, 90, 5, 77, 1};

    bubbleSort(data);

    for (size_t i = 0; i < data.size(); i++) {

        cout << data[i];

        if (i != data.size() - 1) cout << ",";

    }

    cout << endl;

    return 0;

}
