
#include <bits/stdc++.h>
#ifdef __unix__
#include <sys/resource.h>
#endif

using namespace std;

struct EdmondsKarp {
    struct Edge {
        int to;
        long long cap;         // residual capacity
        long long orig_cap;    // original capacity
        int rev;               // index of reverse edge in g[to]
    };

    int n;
    vector<vector<Edge>> g;
    vector<int> parent_edge_idx;
    vector<int> parent_node;

    EdmondsKarp(int n) : n(n), g(n), parent_edge_idx(n), parent_node(n) {}

    void add_edge(int u, int v, long long capacity) {
        Edge fwd{v, capacity, capacity, (int)g[v].size()};
        Edge bwd{u, 0LL, 0LL, (int)g[u].size()};
        g[u].push_back(fwd);
        g[v].push_back(bwd);
    }

    long long bfs(int s, int t) {
        fill(parent_node.begin(), parent_node.end(), -1);
        parent_node[s] = -2;
        queue<pair<int, long long>> q;
        q.push({s, 1e18});

        while (!q.empty()) {
            int u = q.front().first;
            long long flow = q.front().second;
            q.pop();

            for (int i = 0; i < g[u].size(); ++i) {
                Edge &e = g[u][i];
                if (parent_node[e.to] == -1 && e.cap > 0) {
                    parent_node[e.to] = u;
                    parent_edge_idx[e.to] = i;
                    long long new_flow = min(flow, e.cap);
                    if (e.to == t) return new_flow;
                    q.push({e.to, new_flow});
                }
            }
        }
        return 0;
    }

    long long max_flow(int s, int t) {
        long long flow = 0;
        long long new_flow;

        while (new_flow = bfs(s, t)) {
            flow += new_flow;
            int cur = t;
            while (cur != s) {
                int prev = parent_node[cur];
                int idx = parent_edge_idx[cur];
                g[prev][idx].cap -= new_flow;
                int rev_idx = g[prev][idx].rev;
                g[cur][rev_idx].cap += new_flow;
                cur = prev;
            }
        }
        return flow;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, m;
    if (!(cin >> n >> m)) {
        return 0; // no input
    }

    int source = 0;
    int sink = n - 1;

    EdmondsKarp ek(n);

    for (int i = 0; i < m; ++i) {
        int u, v;
        long long cap;
        cin >> u >> v >> cap;
        ek.add_edge(u, v, cap);
    }

    auto start = chrono::high_resolution_clock::now();
    long long max_flow_value = ek.max_flow(source, sink);
    auto end = chrono::high_resolution_clock::now();

    double runtime_ms =
        chrono::duration_cast<chrono::duration<double, std::milli>>(end - start).count();

    // stdout: same style as Python code
    cout << "Maximum Flow: " << max_flow_value << "\n";

    // stderr: metrics
    cerr << "Algorithm: Edmonds-Karp\n";
    cerr << "Nodes: " << n << ", Edges: " << m << "\n";
    cerr << fixed << setprecision(2);
    cerr << "Execution Time: " << runtime_ms << " ms\n";

    // Memory usage (best-effort, Unix only)
#ifdef __unix__
    struct rusage usage;
    if (getrusage(RUSAGE_SELF, &usage) == 0) {
        // ru_maxrss is in kilobytes on most Unix systems
        double memory_mb = usage.ru_maxrss / 1024.0;
        if (memory_mb > 0.0) {
            cerr << "Memory Usage: " << memory_mb << " MB\n";
        }
    }
#endif

    return 0;
}
