#include <iostream>
using namespace std;

int fact(int n) {
    if (n <= 1) return 1;
    return n * fact(n - 1);
}

int main() {
    int total = 0;
    for (int i = 0; i < 10; i++) {
        total += fact(i);
    }
    cout << total << endl;
    return 0;
}
