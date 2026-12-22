#include <stdio.h>
#include <stdlib.h>

#define MAX_NODES 1000

int tree[MAX_NODES];
int n = 0;

void buildTree() {
    char data[5];
    scanf("%s", data);

    if (data[0] == 'e') return;
    if (data[0] == 'x') tree[n++] = -1;
    else tree[n++] = atoi(data);
    buildTree();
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
            printf("OK\n");
        } 
        else if (choice == 2) {
            if (n == 0) printf("ERROR\n");
            else {
                scanf("%d", &target_sum);
                if (hasPathSum(0, target_sum)) printf("YES\n");
                else printf("NO\n");
            }
        } 
        else if (choice == 0) {
            printf("quit\n");
            break;
        }
    }
    return 0;
}
