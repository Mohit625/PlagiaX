#include <iostream>
using namespace std;

int computeFactorial(int n) {
    int result = 1;
    for(int i = 1; i <= n; ++i) {
        result *= i;
    }
    return result;
}

void accumulateFactorial(int& total, int num) {
    total += computeFactorial(num);
}

int calculateTotalSum() {
    int sum = 0;
    for(int i = 1; i <= 10; ++i) {
        accumulateFactorial(sum, i);
    }
    return sum;
}

int main() {
    int total = calculateTotalSum();
    cout << total << endl;
    return 0;
}