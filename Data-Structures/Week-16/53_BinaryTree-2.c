#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct TreeNnode {
    char value;
    struct TreeNnode* leftChild;
    struct TreeNnode* rightChild;
} TreeNode;

TreeNode* tree[100];
int nodeCount = 0;
char allPaths[100][100];
int pathCounter = 0;

TreeNode* initializeNode(char value) {
    TreeNode* newNode = (TreeNode*)malloc(sizeof(TreeNode));
    newNode->value = value;
    newNode->leftChild = NULL;
    newNode->rightChild = NULL;
    return newNode;
}

void readInput() {
    int i;
    char inputData[5];
    nodeCount = 0;
    pathCounter = 0;
    for (i = 0; i < 100; i++) {
        tree[i] = NULL;
    }
    while (1) {
        scanf("%s", inputData);
        if (strcmp(inputData, "end") == 0) {
            printf("OK\n");
            char currentPath[100];
            traversePaths(tree[1], currentPath, 0);
            break;
        } else if (strcmp(inputData, "99") == 0) {
            tree[nodeCount + 1] = NULL;
        } else {
            tree[nodeCount + 1] = initializeNode(inputData[0]);
        }
        nodeCount++;
    }

    for (i = 1; i <= nodeCount; i++) {
        if (tree[i] != NULL) {
            if (2 * i <= nodeCount && tree[2 * i] != NULL) {
                tree[i]->leftChild = tree[2 * i];
            }
            if (2 * i + 1 <= nodeCount && tree[2 * i + 1] != NULL) {
                tree[i]->rightChild = tree[2 * i + 1];
            }
        }
    }
}

void traversePaths(TreeNode* node, char path[], int pathLength) {
    if (node == NULL) {
        return;
    }
    path[pathLength] = node->value;
    pathLength++;
    if (pathCounter >= 100) {
        return;
    }

    if (node->leftChild == NULL && node->rightChild == NULL) {
        int i;
        for (i = 0; i < pathLength; i++) {
            allPaths[pathCounter][i] = path[i];
        }
        allPaths[pathCounter][pathLength] = '\0';
        pathCounter++;
    } else {
        traversePaths(node->leftChild, path, pathLength);
        traversePaths(node->rightChild, path, pathLength);
    }
}

int validatePath(char searchPath[]) {
    int isFound = 0;
    for (int i = 0; i < pathCounter; i++) {
        if (strcmp(searchPath, allPaths[i]) == 0) {
            isFound = 1;
            break;
        }
    }
    return isFound;
}

int main() {
    int command;
    int initialized = 0;
    while (1) {
        scanf("%d", &command);
        switch (command) {
            case 1:
                readInput();
                initialized = 1;
                break;
            case 2: {
                char searchQuery[100];
                if (!initialized) {
                    printf("NULL\n");
                } else {
                    scanf("%s", searchQuery);
                    if (tree[1] == NULL) {
                        printf("NULL\n");
                    } else {
                        if (validatePath(searchQuery)) {
                            printf("YES\n");
                        } else {
                            printf("NO\n");
                        }
                    }
                }
                break;
            }
            case 3: {
                char tempPath[100];
                if (!initialized) {
                    printf("NULL\n");
                } else {
                    pathCounter = 0;
                    traversePaths(tree[1], tempPath, 0);
                    for (int i = 0; i < pathCounter; i++) {
                        printf("%s\n", allPaths[i]);
                    }
                }
                break;
            }
            default:
                printf("quit\n");
                return 0;
        }
    }
}
