#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

int min(int a, int b) {
    return a < b ? a : b;
}

struct Node {
    int vertex;
    struct Node* next;
};

struct Node* createNode(int v) {
    struct Node* newNode = (struct Node*)malloc(sizeof(struct Node));
    newNode->vertex = v;
    newNode->next = NULL;
    return newNode;
}

void addEdge(struct Node** adj, int src, int dest) {
    struct Node* newNode = createNode(dest);
    newNode->next = adj[src];
    adj[src] = newNode;

    newNode = createNode(src);
    newNode->next = adj[dest];
    adj[dest] = newNode;
}

void APUtil(int u, int* disc, int* low, int* parent, bool* ap, struct Node** adj) {
  static int time = 0;
  int children = 0;
  disc[u] = low[u] = ++time;
  struct Node* vNode = adj[u];

  while (vNode != NULL) {
    int v = vNode->vertex;
    if (disc[v] == -1 || v == parent[u]) {
      if (disc[v] == -1) {
        children++;
        parent[v] = u;
        APUtil(v, disc, low, parent, ap, adj);
        low[u] = min(low[u], disc[v]); // Update unconditionally for back edges
        if (parent[u] == -1 && children > 1)
          ap[u] = true;
        if (parent[u] != -1 && low[v] >= disc[u])
          ap[u] = true;
      }
    } else {
      low[u] = min(low[u], disc[v]); // Update unconditionally for back edges
    }
    vNode = vNode->next;
  }
}

void AP(struct Node** adj, int V) {
    int* disc = (int*)malloc(V * sizeof(int));
    int* low = (int*)malloc(V * sizeof(int));
    int* parent = (int*)malloc(V * sizeof(int));
    bool* ap = (bool*)malloc(V * sizeof(bool));

    for (int i = 0; i < V; i++) {
        disc[i] = -1;
        low[i] = -1;
        parent[i] = -1;
        ap[i] = false;
    }

    for (int i = 0; i < V; i++) {
        if (disc[i] == -1)
            APUtil(i, disc, low, parent, ap, adj);
    }

    bool has_ap = false;
    for (int i = 0; i < V; i++) {
        if (ap[i]) {
            has_ap = true;
            break;
        }
    }
    if (has_ap) {
        for (int i = 0; i < V; i++) {
            if (ap[i]) {
                printf("%d ", i);
            }
        }
        printf("\n");
    } else {
        printf("NO\n");
    }

    free(disc);
    free(low);
    free(parent);
    free(ap);
}

void clearAdjacencyList(struct Node** adj, int V) {
    for (int i = 0; i < V; i++) {
        struct Node* temp;
        while (adj[i]) {
            temp = adj[i];
            adj[i] = adj[i]->next;
            free(temp);
        }
    }
    free(adj);
}

int main() {
    char buffer[256];
    while (1) {
        int V = 0;
        struct Node** adj = NULL;

        while (1) {
            fgets(buffer, sizeof(buffer), stdin);
            if (buffer[0] == '-' && buffer[1] == '1' && buffer[2] == ' ' && buffer[3] == '-' && buffer[4] == '1')
                break;
            int src, dest;
            if (sscanf(buffer, "%d %d", &src, &dest) == 2) {
                if (src > V) V = src;
                if (dest > V) V = dest;
                if (!adj) {
                    adj = (struct Node**)malloc((V + 1) * sizeof(struct Node*));
                    for (int i = 0; i <= V; i++) {
                        adj[i] = NULL;
                    }
                } else if (V >= sizeof(adj) / sizeof(adj[0])) {
                    adj = (struct Node**)realloc(adj, (V + 1) * sizeof(struct Node*));
                    for (int i = sizeof(adj) / sizeof(adj[0]); i <= V; i++) {
                        adj[i] = NULL;
                    }
                }
                addEdge(adj, src, dest);
            }
        }
        printf("OK\n");
        AP(adj, V + 1);

        clearAdjacencyList(adj, V + 1);

        fgets(buffer, sizeof(buffer), stdin);
        if (buffer[0] == 'e')
            break;
    }
    printf("quit\n");
    return 0;
}
