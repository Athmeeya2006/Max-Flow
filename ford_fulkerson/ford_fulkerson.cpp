
#include <bits/stdc++.h>
#ifdef __unix__
#include <sys/resource.h>
#endif

using namespace std;

struct FordFulkerson {
    struct Edge {
        int to;
        long long cap;         // residual capacity
        long long orig_cap;    // original capacity
        int rev;               // index of reverse edge in g[to]
    };

    int n;
    vector<vector<Edge>> g;
    vector<bool> visited;

    FordFulkerson(int n) : n(n), g(n), visited(n) {}

    void add_edge(int u, int v, long long capacity) {
        Edge fwd{v, capacity, capacity, (int)g[v].size()};
        Edge bwd{u, 0LL, 0LL, (int)g[u].size()};
        g[u].push_back(fwd);
        g[v].push_back(bwd);
    }

    long long dfs(int u, int t, long long flow) {
        if (u == t) return flow;
        visited[u] = true;

        for (auto &e : g[u]) {
            if (!visited[e.to] && e.cap > 0) {
                long long new_flow = min(flow, e.cap);
                long long pushed = dfs(e.to, t, new_flow);
                if (pushed > 0) {
                    e.cap -= pushed;
                    g[e.to][e.rev].cap += pushed;
                    return pushed;
                }
            }
        }
        return 0;
    }

    long long max_flow(int s, int t) {
        long long flow = 0;
        while (true) {
            fill(visited.begin(), visited.end(), false);
            long long pushed = dfs(s, t, 1e18);
            if (pushed == 0) break;
            flow += pushed;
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

    FordFulkerson ff(n);

    for (int i = 0; i < m; ++i) {
        int u, v;
        long long cap;
        cin >> u >> v >> cap;
        ff.add_edge(u, v, cap);
    }

    auto start = chrono::high_resolution_clock::now();
    long long max_flow_value = ff.max_flow(source, sink);
    auto end = chrono::high_resolution_clock::now();

    double runtime_ms =
        chrono::duration_cast<chrono::duration<double, std::milli>>(end - start).count();

    // stdout: same style as Python code
    cout << "Maximum Flow: " << max_flow_value << "\n";

    // stderr: metrics
    cerr << "Algorithm: Ford-Fulkerson\n";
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
