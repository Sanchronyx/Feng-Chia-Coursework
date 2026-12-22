#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_NODES 1000

typedef struct Treenode {
    char value;
    struct Treenode *left;
    struct Treenode *right;
} TreeNode;

TreeNode* createNode(char value) {
    if (value == '9') return NULL; // '99' is represented as '9' in input
    TreeNode *node = (TreeNode *)malloc(sizeof(TreeNode));
    node->value = value;
    node->left = node->right = NULL;
    return node;
}

void insertNodes(TreeNode **nodes, int *index, char *input) {
    int i = 0;
    while (input[i] != '\0' && input[i] != '\n') {
        if (input[i] != ' ') {
            nodes[(*index)++] = createNode(input[i]);
        }
        i++;
    }
}

TreeNode* constructTree(TreeNode **nodes, int size) {
    if (size == 0) return NULL;
    TreeNode *root = nodes[0];
    int j = 1;
    for (int i = 0; i < size; i++) {
        if (nodes[i] != NULL) {
            if (j < size) nodes[i]->left = nodes[j++];
            if (j < size) nodes[i]->right = nodes[j++];
        }
    }
    return root;
}

int checkPath(TreeNode *root, const char *path) {
    TreeNode *current = root;
    while (*path && current) {
        if (current->value != *path) return 0;
        path++;
        if (*path) {
            if (current->left && current->left->value == *path) {
                current = current->left;
            } else if (current->right && current->right->value == *path) {
                current = current->right;
            } else {
                return 0;
            }
        }
    }
    return *path == '\0';
}

void freeTree(TreeNode *root) {
    if (root == NULL) return;
    freeTree(root->left);
    freeTree(root->right);
    free(root);
}

int main() {
    char input[1024];
    TreeNode *nodes[MAX_NODES];
    TreeNode *root = NULL;
    int index;

    while (1) {
        fgets(input, sizeof(input), stdin);
        if (input[0] == '1') {
            if (root != NULL) {
                freeTree(root);
                root = NULL;
            }
            index = 0;
            while (1) {
                fgets(input, sizeof(input), stdin);
                if (strncmp(input, "end", 3) == 0) break;
                insertNodes(nodes, &index, input);
            }
            root = constructTree(nodes, index);
            printf("OK\n");
        } else if (input[0] == '2') {
            if (root == NULL) {
                printf("NULL\n");
                continue;
            }
            fgets(input, sizeof(input), stdin);
            input[strcspn(input, "\n")] = 0; // Remove newline character
            printf(checkPath(root, input) ? "YES\n" : "NO\n");
        } else if (input[0] == '0') {
            break;
        }
    }

    if (root != NULL) {
        freeTree(root);
    }
    printf("quit\n");
    return 0;
}
