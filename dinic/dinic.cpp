
#include <bits/stdc++.h>
#ifdef __unix__
#include <sys/resource.h>
#endif

using namespace std;

struct Dinic {
    struct Edge {
        int to;
        long long cap;         // residual capacity
        long long orig_cap;    // original capacity
        int rev;               // index of reverse edge in g[to]
    };

    int n;
    vector<vector<Edge>> g;
    vector<int> level;
    vector<int> ptr;

    Dinic(int n) : n(n), g(n), level(n), ptr(n) {}

    void add_edge(int u, int v, long long capacity) {
        Edge fwd{v, capacity, capacity, (int)g[v].size()};
        Edge bwd{u, 0LL, 0LL, (int)g[u].size()};
        g[u].push_back(fwd);
        g[v].push_back(bwd);
    }

    bool bfs(int s, int t) {
        fill(level.begin(), level.end(), -1);
        level[s] = 0;
        queue<int> q;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (const auto &e : g[u]) {
                if (e.cap > 0 && level[e.to] == -1) {
                    level[e.to] = level[u] + 1;
                    q.push(e.to);
                }
            }
        }
        return level[t] != -1;
    }

    long long dfs(int u, int t, long long pushed) {
        if (pushed == 0 || u == t) return pushed;
        for (int &cid = ptr[u]; cid < g[u].size(); ++cid) {
            auto &e = g[u][cid];
            if (level[u] + 1 != level[e.to] || e.cap == 0) continue;
            long long tr = dfs(e.to, t, min(pushed, e.cap));
            if (tr == 0) continue;
            e.cap -= tr;
            g[e.to][e.rev].cap += tr;
            return tr;
        }
        return 0;
    }

    long long max_flow(int s, int t) {
        long long flow = 0;
        while (bfs(s, t)) {
            fill(ptr.begin(), ptr.end(), 0);
            while (long long pushed = dfs(s, t, 1e18)) {
                flow += pushed;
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

    Dinic dinic(n);

    for (int i = 0; i < m; ++i) {
        int u, v;
        long long cap;
        cin >> u >> v >> cap;
        dinic.add_edge(u, v, cap);
    }

    auto start = chrono::high_resolution_clock::now();
    long long max_flow_value = dinic.max_flow(source, sink);
    auto end = chrono::high_resolution_clock::now();

    double runtime_ms =
        chrono::duration_cast<chrono::duration<double, std::milli>>(end - start).count();

    // stdout: same style as Python code
    cout << "Maximum Flow: " << max_flow_value << "\n";

    // stderr: metrics
    cerr << "Algorithm: Dinic\n";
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
