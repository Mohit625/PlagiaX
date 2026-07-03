#include <bits/stdc++.h>
using namespace std;

using Graph = deque<deque<int>>;
using Visited = deque<char>;

void dfsIterBody(int cur, const Graph& g, Visited& vis, deque<int>& st) {
    if (!vis[cur]) {
        vis[cur] = 1;
        for (int nb : g[cur]) {
            if (vis[nb]) {
                // no action
            } else {
                st.push_back(nb);
            }
        }
    }
}

void dfsIter(int start, const Graph& g, Visited& vis) {
    deque<int> st;
    st.push_back(start);
    for ( ; !st.empty(); ) {
        int cur = st.back();
        st.pop_back();
        dfsIterBody(cur, g, vis, st);
    }
}

void countCompBody(int node, const Graph& g, Visited& vis, int& cnt) {
    if (vis[node]) return;
    dfsIter(node, g, vis);
    ++cnt;
}

int countComponents(const Graph& g, int n) {
    Visited vis(n, 0);
    int cnt = 0;
    int node = 0;
    while (node < n) {
        countCompBody(node, g, vis, cnt);
        ++node;
    }
    return cnt;
}

void execute() {
    int n = 8;
    Graph graph = {
        {1}, {0, 2}, {1}, {4}, {3}, {6, 7}, {5}, {5}
    };
    cout << countComponents(graph, n) << endl;
}

int main() {
    execute();
    return 0;
}