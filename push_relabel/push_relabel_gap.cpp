
#include <bits/stdc++.h>

using namespace std;

struct PushRelabelGap {
    struct Edge {
        int to;
        long long cap;         // residual capacity
        long long orig_cap;    // original capacity
        int rev;               // index of reverse edge
    };

    int n;
    vector<vector<Edge>> g;
    vector<long long> excess;
    vector<int> height;
    vector<int> count; // For Gap Heuristic: count[h] = number of nodes with height h
    vector<bool> active;
    vector<int> ptr; // Current arc optimization
    queue<int> Q;

    PushRelabelGap(int n) : n(n), g(n), excess(n), height(n), count(2 * n + 1), active(n), ptr(n, 0) {}

    void add_edge(int u, int v, long long capacity) {
        Edge fwd{v, capacity, capacity, (int)g[v].size()};
        Edge bwd{u, 0LL, 0LL, (int)g[u].size()};
        g[u].push_back(fwd);
        g[v].push_back(bwd);
    }

    void enqueue(int u) {
        if (!active[u] && excess[u] > 0) {
            active[u] = true;
            Q.push(u);
        }
    }

    void push(int u, Edge &e) {
        long long amount = min(excess[u], e.cap);
        if (amount > 0 && height[u] == height[e.to] + 1) {
            e.cap -= amount;
            g[e.to][e.rev].cap += amount;
            excess[u] -= amount;
            excess[e.to] += amount;
            enqueue(e.to);
        }
    }

    void gap(int k) {
        for (int v = 0; v < n; v++) {
            if (height[v] >= k && height[v] < n + 1) { // Only lift nodes that are not already "dead" (height >= n+1)
                count[height[v]]--;
                height[v] = max(height[v], n + 1);
                count[height[v]]++;
                enqueue(v); // Enqueue to discharge (though they won't push, they might need to be processed)
            }
        }
    }

    void relabel(int u) {
        count[height[u]]--;
        int min_height = 2 * n;
        for (const auto &e : g[u]) {
            if (e.cap > 0) {
                min_height = min(min_height, height[e.to]);
            }
        }
        
        int old_height = height[u];
        height[u] = min_height + 1;
        count[height[u]]++;
        
        if (old_height < n + 1 && count[old_height] == 0) {
            gap(old_height);
        }
    }

    void discharge(int u) {
        while (excess[u] > 0) {
            if (ptr[u] < (int)g[u].size()) {
                Edge &e = g[u][ptr[u]];
                if (e.cap > 0 && height[u] == height[e.to] + 1) {
                    push(u, e);
                } else {
                    ptr[u]++;
                }
            } else {
                relabel(u);
                ptr[u] = 0;
            }
        }
    }

    long long max_flow(int s, int t) {
        fill(excess.begin(), excess.end(), 0);
        fill(height.begin(), height.end(), 0);
        fill(count.begin(), count.end(), 0);
        fill(active.begin(), active.end(), false);

        height[s] = n;
        active[s] = active[t] = true; // Source and sink never active in queue
        count[0] = n - 1;
        count[n] = 1;

        // Preflow
        for (auto &e : g[s]) {
            if (e.cap > 0) {
                long long amt = e.cap;
                e.cap -= amt;
                g[e.to][e.rev].cap += amt;
                excess[e.to] += amt;
                excess[s] -= amt;
                enqueue(e.to);
            }
        }

        while (!Q.empty()) {
            int u = Q.front();
            Q.pop();
            active[u] = false;
            discharge(u);
        }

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
    if (!(cin >> n >> m)) return 0;

    int source = 0;
    int sink = n - 1;

    PushRelabelGap pr(n);

    for (int i = 0; i < m; ++i) {
        int u, v;
        long long cap;
        cin >> u >> v >> cap;
        pr.add_edge(u, v, cap);
    }

    auto start = chrono::high_resolution_clock::now();
    long long max_flow_value = pr.max_flow(source, sink);
    auto end = chrono::high_resolution_clock::now();

    double runtime_ms = chrono::duration_cast<chrono::duration<double, std::milli>>(end - start).count();

    cout << "Maximum Flow: " << max_flow_value << "\n";
    cerr << "Algorithm: Push-Relabel (Gap Heuristic)\n";
    cerr << "Nodes: " << n << ", Edges: " << m << "\n";
    cerr << fixed << setprecision(2);
    cerr << "Execution Time: " << runtime_ms << " ms\n";

    return 0;
}
