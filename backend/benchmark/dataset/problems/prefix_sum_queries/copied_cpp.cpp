// copy

#include <iostream>

#include <vector>

using namespace std;



vector<int> buildPrefix(const vector<int>& arr) {

    vector<int> prefix(arr.size() + 1, 0);

    for (size_t i = 0; i < arr.size(); i++) {

        prefix[i + 1] = prefix[i] + arr[i];

    }

    return prefix;

}



int rangeSum(const vector<int>& prefix, int l, int r) {

    return prefix[r + 1] - prefix[l];

}



int main() {

    vector<int> data = {3, 1, 4, 1, 5, 9, 2, 6, 5, 3};

    vector<int> prefix = buildPrefix(data);

    int queries[4][2] = {{0, 3}, {2, 6}, {0, 9}, {5, 5}};

    int total = 0;

    for (auto& q : queries) {

        total += rangeSum(prefix, q[0], q[1]);

    }

    cout << total << endl;

    return 0;

}
