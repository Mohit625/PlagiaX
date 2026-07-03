"""The 10 'original' algorithm implementations the benchmark dataset is
built from — one Python + one C++ version each, covering every topic the
spec asked for (loops, recursion, DP, graph algorithms, sorting, prefix
sums). build_dataset.py derives copied/human-rewritten/AI-rewritten variants
from these; nothing here is hand-edited per variant.
"""

PROBLEMS = {
    "factorial_recursive": {
        "topics": ["recursion", "loops"],
        "python": '''def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)


total = 0
for i in range(1, 11):
    total += factorial(i)
print(total)
''',
        "cpp": '''#include <iostream>
using namespace std;

int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int main() {
    int total = 0;
    for (int i = 1; i <= 10; i++) {
        total += factorial(i);
    }
    cout << total << endl;
    return 0;
}
''',
    },
    "fibonacci_memo": {
        "topics": ["recursion", "dp"],
        "python": '''memo = {}


def fib(n):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    result = fib(n - 1) + fib(n - 2)
    memo[n] = result
    return result


total = 0
for i in range(20):
    total += fib(i)
print(total)
''',
        "cpp": '''#include <iostream>
#include <unordered_map>
using namespace std;

unordered_map<int, long long> memo;

long long fib(int n) {
    if (memo.count(n)) return memo[n];
    if (n <= 1) return n;
    long long result = fib(n - 1) + fib(n - 2);
    memo[n] = result;
    return result;
}

int main() {
    long long total = 0;
    for (int i = 0; i < 20; i++) {
        total += fib(i);
    }
    cout << total << endl;
    return 0;
}
''',
    },
    "binary_search": {
        "topics": ["loops"],
        "python": '''def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


arr = list(range(0, 200, 2))
found = 0
for target in [4, 50, 198, 7, 101]:
    if binary_search(arr, target) != -1:
        found += 1
print(found)
''',
        "cpp": '''#include <iostream>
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
''',
    },
    "bubble_sort": {
        "topics": ["loops", "sorting"],
        "python": '''def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr


data = [64, 34, 25, 12, 22, 11, 90, 5, 77, 1]
sorted_data = bubble_sort(data)
print(",".join(str(x) for x in sorted_data))
''',
        "cpp": '''#include <iostream>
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
''',
    },
    "merge_sort": {
        "topics": ["recursion", "sorting"],
        "python": '''def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return merge(left, right)


def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


data = [38, 27, 43, 3, 9, 82, 10, 1, 99, 56]
sorted_data = merge_sort(data)
print(",".join(str(x) for x in sorted_data))
''',
        "cpp": '''#include <iostream>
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
''',
    },
    "prefix_sum_queries": {
        "topics": ["loops", "prefix_sums"],
        "python": '''def build_prefix(arr):
    prefix = [0] * (len(arr) + 1)
    for i in range(len(arr)):
        prefix[i + 1] = prefix[i] + arr[i]
    return prefix


def range_sum(prefix, l, r):
    return prefix[r + 1] - prefix[l]


data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]
prefix = build_prefix(data)
queries = [(0, 3), (2, 6), (0, 9), (5, 5)]
total = 0
for l, r in queries:
    total += range_sum(prefix, l, r)
print(total)
''',
        "cpp": '''#include <iostream>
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
''',
    },
    "max_subarray_kadane": {
        "topics": ["dp", "prefix_sums"],
        "python": '''def max_subarray(arr):
    best = arr[0]
    current = arr[0]
    for x in arr[1:]:
        current = max(x, current + x)
        best = max(best, current)
    return best


data = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3]
print(max_subarray(data))
''',
        "cpp": '''#include <iostream>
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
''',
    },
    "knapsack_01": {
        "topics": ["dp"],
        "python": '''def knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if weights[i - 1] <= w:
                with_item = dp[i - 1][w - weights[i - 1]] + values[i - 1]
                dp[i][w] = max(dp[i][w], with_item)
    return dp[n][capacity]


weights = [2, 3, 4, 5, 9]
values = [3, 4, 5, 8, 10]
capacity = 20
print(knapsack(weights, values, capacity))
''',
        "cpp": '''#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;

int knapsack(const vector<int>& weights, const vector<int>& values, int capacity) {
    int n = weights.size();
    vector<vector<int>> dp(n + 1, vector<int>(capacity + 1, 0));
    for (int i = 1; i <= n; i++) {
        for (int w = 0; w <= capacity; w++) {
            dp[i][w] = dp[i - 1][w];
            if (weights[i - 1] <= w) {
                int withItem = dp[i - 1][w - weights[i - 1]] + values[i - 1];
                dp[i][w] = max(dp[i][w], withItem);
            }
        }
    }
    return dp[n][capacity];
}

int main() {
    vector<int> weights = {2, 3, 4, 5, 9};
    vector<int> values = {3, 4, 5, 8, 10};
    int capacity = 20;
    cout << knapsack(weights, values, capacity) << endl;
    return 0;
}
''',
    },
    "graph_bfs_shortest_path": {
        "topics": ["graph", "loops"],
        "python": '''from collections import deque


def bfs(graph, start, n):
    dist = [-1] * n
    dist[start] = 0
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if dist[neighbor] == -1:
                dist[neighbor] = dist[node] + 1
                queue.append(neighbor)
    return dist


n = 7
graph = {0: [1, 2], 1: [0, 3], 2: [0, 3], 3: [1, 2, 4], 4: [3, 5], 5: [4, 6], 6: [5]}
dist = bfs(graph, 0, n)
print(sum(dist))
''',
        "cpp": '''#include <iostream>
#include <vector>
#include <queue>
using namespace std;

vector<int> bfs(const vector<vector<int>>& graph, int start, int n) {
    vector<int> dist(n, -1);
    dist[start] = 0;
    queue<int> q;
    q.push(start);
    while (!q.empty()) {
        int node = q.front(); q.pop();
        for (int neighbor : graph[node]) {
            if (dist[neighbor] == -1) {
                dist[neighbor] = dist[node] + 1;
                q.push(neighbor);
            }
        }
    }
    return dist;
}

int main() {
    int n = 7;
    vector<vector<int>> graph = {
        {1, 2}, {0, 3}, {0, 3}, {1, 2, 4}, {3, 5}, {4, 6}, {5}
    };
    vector<int> dist = bfs(graph, 0, n);
    int total = 0;
    for (int d : dist) total += d;
    cout << total << endl;
    return 0;
}
''',
    },
    "graph_connected_components": {
        "topics": ["graph"],
        "python": '''def count_components(graph, n):
    visited = [False] * n

    def dfs(node):
        stack = [node]
        while stack:
            cur = stack.pop()
            if visited[cur]:
                continue
            visited[cur] = True
            for neighbor in graph[cur]:
                if not visited[neighbor]:
                    stack.append(neighbor)

    count = 0
    for node in range(n):
        if not visited[node]:
            dfs(node)
            count += 1
    return count


n = 8
graph = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: [6, 7], 6: [5], 7: [5]}
print(count_components(graph, n))
''',
        "cpp": '''#include <iostream>
#include <vector>
using namespace std;

void dfs(int start, const vector<vector<int>>& graph, vector<bool>& visited) {
    vector<int> stack;
    stack.push_back(start);
    while (!stack.empty()) {
        int cur = stack.back();
        stack.pop_back();
        if (visited[cur]) continue;
        visited[cur] = true;
        for (int neighbor : graph[cur]) {
            if (!visited[neighbor]) stack.push_back(neighbor);
        }
    }
}

int countComponents(const vector<vector<int>>& graph, int n) {
    vector<bool> visited(n, false);
    int count = 0;
    for (int node = 0; node < n; node++) {
        if (!visited[node]) {
            dfs(node, graph, visited);
            count++;
        }
    }
    return count;
}

int main() {
    int n = 8;
    vector<vector<int>> graph = {
        {1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}
    };
    cout << countComponents(graph, n) << endl;
    return 0;
}
''',
    },
}
