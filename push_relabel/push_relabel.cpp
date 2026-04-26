

#include <bits/stdc++.h>
#ifdef __unix__
#include <sys/resource.h>
#endif

using namespace std;

struct PushRelabel {
    struct Edge {
        int to;
        long long cap;         // residual capacity
        long long orig_cap;    // original capacity (only for forward edges)
        int rev;               // index of reverse edge in g[to]
    };

    int n;
    vector<vector<Edge>> g;
    vector<long long> excess;
    vector<int> height;
    vector<int> ptr;

    PushRelabel(int n) : n(n), g(n), excess(n), height(n), ptr(n) {}

    void add_edge(int u, int v, long long capacity) {
        Edge fwd{v, capacity, capacity, (int)g[v].size()};
        Edge bwd{u, 0LL, 0LL, (int)g[u].size()};
        g[u].push_back(fwd);
        g[v].push_back(bwd);
    }

    void push(int u, Edge &e) {
        long long amount = min(excess[u], e.cap);
        if (amount <= 0) return;
        e.cap -= amount;
        g[e.to][e.rev].cap += amount;
        excess[u] -= amount;
        excess[e.to] += amount;
    }

    void relabel(int u) {
        int min_height = INT_MAX;
        for (const auto &e : g[u]) {
            if (e.cap > 0) {
                min_height = min(min_height, height[e.to]);
            }
        }
        // If no admissible edges, min_height is INT_MAX. 
        // We should set height to something larger than current, or effectively infinity.
        if (min_height == INT_MAX) {
             height[u] = n + 1; // Disconnected from everything useful
        } else {
             height[u] = min_height + 1;
        }
    }

    void discharge(int u, int s, int t) {
        while (excess[u] > 0) {
            if (ptr[u] == (int)g[u].size()) {
                relabel(u);
                ptr[u] = 0;
            } else {
                Edge &e = g[u][ptr[u]];
                if (e.cap > 0 && height[u] == height[e.to] + 1) {
                    push(u, e);
                } else {
                    ++ptr[u];
                }
            }
        }
    }

    long long max_flow(int s, int t) {
        // Initialize
        fill(excess.begin(), excess.end(), 0);
        fill(height.begin(), height.end(), 0);
        fill(ptr.begin(), ptr.end(), 0);

        height[s] = n;

        // Preflow from source
        for (auto &e : g[s]) {
            if (e.cap > 0) {
                long long amt = e.cap;
                e.cap -= amt;
                g[e.to][e.rev].cap += amt;
                excess[e.to] += amt;
                excess[s] -= amt;
            }
        }

        // Relabel-to-front
        list<int> vertices;
        for (int i = 0; i < n; ++i) {
            if (i != s && i != t) vertices.push_back(i);
        }

        for (auto it = vertices.begin(); it != vertices.end(); ) {
            int u = *it;
            int old_height = height[u];
            discharge(u, s, t);
            if (height[u] > old_height) {
                vertices.erase(it);
                vertices.push_front(u);
                it = vertices.begin();
            } else {
                ++it;
            }
        }

        // Compute flow as total out of source using original capacities
        long long flow = 0;
        for (const auto &e : g[s]) {
            if (e.orig_cap > 0) {
                flow += (e.orig_cap - e.cap);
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

    PushRelabel pr(n);

    for (int i = 0; i < m; ++i) {
        int u, v;
        long long cap;
        cin >> u >> v >> cap;
        pr.add_edge(u, v, cap);
    }

    auto start = chrono::high_resolution_clock::now();
    long long max_flow_value = pr.max_flow(source, sink);
    auto end = chrono::high_resolution_clock::now();

    double runtime_ms =
        chrono::duration_cast<chrono::duration<double, std::milli>>(end - start).count();

    // stdout: same style as your Python code
    cout << "Maximum Flow: " << max_flow_value << "\n";

    // stderr: metrics
    cerr << "Algorithm: PushRelabel\n";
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
