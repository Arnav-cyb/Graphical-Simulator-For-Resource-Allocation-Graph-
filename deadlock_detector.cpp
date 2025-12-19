#include <iostream>
#include <vector>
#include <map>
using namespace std;

class RAG {
    map<string,int> id;
    vector<vector<int>> adj;
    vector<string> name;

public:
    void addNode(string n) {
        if(!id.count(n)) {
            id[n] = name.size();
            name.push_back(n);
            adj.push_back({});
        }
    }

    void addEdge(string u, string v) {
        addNode(u);
        addNode(v);
        adj[id[u]].push_back(id[v]);
    }

    bool dfs(int v, vector<int>& state, vector<int>& parent, int& start, int& end) {
        state[v] = 1;
        for(int u : adj[v]) {
            if(state[u] == 0) {
                parent[u] = v;
                if(dfs(u, state, parent, start, end)) return true;
            }
            else if(state[u] == 1) {
                start = u;
                end = v;
                return true;
            }
        }
        state[v] = 2;
        return false;
    }

    void detectDeadlock() {
        int n = adj.size();
        vector<int> state(n,0), parent(n,-1);
        int start=-1, end=-1;

        for(int i=0;i<n;i++)
            if(state[i]==0 && dfs(i,state,parent,start,end))
                break;

        if(start==-1) {
            cout<<"No Deadlock\n";
            return;
        }

        vector<int> cycle;
        cycle.push_back(start);
        for(int v=end; v!=start; v=parent[v])
            cycle.push_back(v);
        cycle.push_back(start);

        for(int i=cycle.size()-1;i>=0;i--) {
            cout<<name[cycle[i]];
            if(i) cout<<" -> ";
        }
        cout<<endl;
    }
};

int main() {
    RAG g;

    // P1 holds R1, requests R2
    // P2 holds R2, requests R1
    g.addEdge("R1","P1");
    g.addEdge("P1","R2");
    g.addEdge("R2","P2");
    g.addEdge("P2","R1");

    g.detectDeadlock();
    return 0;
}
