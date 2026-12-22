#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

#define MAX_NODES 1000

int tree[MAX_NODES];
int n = 0;
bool treeBuilt = false; // Flag to indicate if the tree has been built

void buildTree() {
    char data[5];
    scanf("%s", data);

    if (data[0] == 'e') return;
    if (data[0] == 'x') tree[n++] = -1;
    else tree[n++] = atoi(data);
    buildTree();
}

void printPath(int path[], int pathLen, int target_sum) {
    int current_sum = 0;
    printf("%d", path[0]);
    current_sum += path[0];
    for (int i = 1; i < pathLen; i++) {
        printf("+%d", path[i]);
        current_sum += path[i];
    }
    if (current_sum == target_sum)
        printf("=%d\n", target_sum);
    else
        printf("\n");
}

int findPathsUtil(int node, int target_sum, int path[], int pathLen, int current_sum) {
    if (node >= n || tree[node] == -1) return 0;

    path[pathLen++] = tree[node];
    current_sum += tree[node];

    if (2 * node + 1 >= n || (tree[2 * node + 1] == -1 && tree[2 * node + 2] == -1)) {
        if (current_sum == target_sum) {
            printPath(path, pathLen, target_sum);
            return 1;
        } else {
            return 0;
        }
    }

    int left = findPathsUtil(2 * node + 1, target_sum, path, pathLen, current_sum);
    int right = findPathsUtil(2 * node + 2, target_sum, path, pathLen, current_sum);

    return left + right;
}

void findPaths(int target_sum) {
    int path[MAX_NODES];
    int count = findPathsUtil(0, target_sum, path, 0, 0); // Pass current_sum as well
    if (count == 0) printf("NO\n");
}

int hasPathSum(int node, int target_sum) {
    if (node >= n || tree[node] == -1) return 0;
    int remaining_sum = target_sum - tree[node];
    if (remaining_sum == 0 && (2 * node + 1 >= n || (tree[2 * node + 1] == -1 && tree[2 * node + 2] == -1))) return 1;
    return hasPathSum(2 * node + 1, remaining_sum) || hasPathSum(2 * node + 2, remaining_sum);
}

int main() {
    int choice, target_sum;
    while (1) {
        scanf("%d", &choice);
        if (choice == 1) {
            n = 0;
            buildTree();
            treeBuilt = true; 
            printf("OK\n");
        }
        else if (choice == 2) {
            if (!treeBuilt) {
                printf("ERROR\n");
            } else {
                scanf("%d", &target_sum);
                if (hasPathSum(0, target_sum))
                    printf("YES\n");
                else
                    printf("NO\n");
            }
        }
        else if (choice == 3) { 
            if (!treeBuilt) printf("ERROR\n");
            else {
                scanf("%d", &target_sum);
                findPaths(target_sum);
            }
        }
        else if (choice == 0) {
            printf("quit\n");
            break;
        }
    }
    return 0;
}
