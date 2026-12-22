#include <stdio.h>
#include <stdbool.h>

#define MAX_CITIES 100
#define INF 1000000

int graph[MAX_CITIES][MAX_CITIES];
int n;

void initialize() {
    for (int i = 0; i < MAX_CITIES; i++) {
        for (int j = 0; j < MAX_CITIES; j++) {
            graph[i][j] = INF;
        }
        graph[i][i] = 0; // Distance from a city to itself is 0
    }
}

void floydWarshall() {
    for (int k = 1; k <= n; k++) {
        for (int i = 1; i <= n; i++) {
            for (int j = 1; j <= n; j++) {
                if (graph[i][k] + graph[k][j] < graph[i][j]) {
                    graph[i][j] = graph[i][k] + graph[k][j];
                }
            }
        }
    }
}

int findCheapestPrice(int from, int to, int stops) {
    if (stops < 0) return INF; // No route within the stops constraint
    return graph[from][to];
}

int main() {
    int m, from, to, stop, query_count;
    scanf("%d", &m);
    scanf("%d %d", &n, &query_count);

    initialize();

    for (int i = 0; i < m; i++) {
        scanf("%d %d %d", &from, &to, &stop);
        if (stop < graph[from][to]) {
            graph[from][to] = stop;
        }
    }

    floydWarshall(); // Apply Floyd-Warshall algorithm to find shortest paths

    int queries[query_count][3];
    for (int i = 0; i < query_count; i++) {
        scanf("%d %d %d", &queries[i][0], &queries[i][1], &queries[i][2]);
    }

    for (int i = 0; i < query_count; i++) {
        int result = findCheapestPrice(queries[i][0], queries[i][1], queries[i][2]);
        if (result == INF) {
            printf("NO\n");
        } else {
            printf("%d\n", result);
        }
    }

    return 0;
}
