// copy

#include <iostream>

#include <vector>

#include <algorithm>

using namespace std;



int maxSubarray(const vector<int>& arr) {

    int best = arr[0];

    int current = arr[0];

    for (size_t i = 1; i < arr.size(); i++) {

        current = max(arr[i], current + arr[i]);

        best = max(best, current);

    }

    return best;

}



int main() {

    vector<int> data = {-2, 1, -3, 4, -1, 2, 1, -5, 4, 3};

    cout << maxSubarray(data) << endl;

    return 0;

}
