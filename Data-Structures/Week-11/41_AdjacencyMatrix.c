#include <stdio.h>
#include <stdbool.h>

#define MAX_NODES 100

int main() {
    int adj[MAX_NODES][MAX_NODES] = {0};
    int numNodes = 0;
    int x, y;
    printf("input:\n");
  	printf("matrix:\n");

    while (true) {
        scanf("%d %d", &x, &y);
        if (x == -1 && y == -1) break;
        adj[x][y] = 1;
        adj[y][x] = 1;

        if (x >= numNodes) numNodes = x + 1;
        if (y >= numNodes) numNodes = y + 1;
    }
    
    for (int i = 0; i < numNodes; i++) {
        for (int j = 0; j < numNodes; j++) {
            printf("%d", adj[i][j]);
            if (i != numNodes - 1 || j != numNodes - 1) printf(" ");
        }
        if (i != numNodes - 1) printf("\n");
    }
    return 0;
}