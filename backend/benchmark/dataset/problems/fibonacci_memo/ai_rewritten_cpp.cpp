#include <iostream>
#include <vector>
using namespace std;

vector<long long> generate_sequence(int limit) {
    vector<long long> store(limit + 1);
    if (limit >= 0) store[0] = 0;
    if (limit >= 1) store[1] = 1;
    for (int i = 2; i <= limit; ++i) {
        store[i] = store[i-1] + store[i-2];
    }
    return store;
}

long long accumulate_values(const vector<long long>& data) {
    long long total = 0;
    for (size_t i = 0; i < data.size(); ++i) {
        total += data[i];
    }
    return total;
}

int main() {
    const int target = 19;
    vector<long long> sequence = generate_sequence(target);
    long long result = accumulate_values(sequence);
    cout << result << endl;
    return 0;
}