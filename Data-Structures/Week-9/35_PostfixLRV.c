#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>

/* Tree structure */
typedef struct treeNode {
    char data;
    struct treeNode* left;
    struct treeNode* right;
} TreeNode;

/* Create a tree node */
TreeNode* createNode(char data) {
    TreeNode* newNode = (TreeNode*)malloc(sizeof(TreeNode));
    newNode->data = data;
    newNode->left = NULL;
    newNode->right = NULL;
    return newNode;
}

/* Check if a character is an operator */
bool isOperator(char c) {
    return c == 'v' || c == '^' || c == '-';
}

/* Build the logic tree from an expression */
TreeNode* buildLogicTree(char* expression, int start, int end) {
    if (start > end)
        return NULL;

    TreeNode* root = NULL;
    int minPrecedence = 3;
    int minPrecedencePos = -1;
    int parenthesesCount = 0;

    for (int i = start; i <= end; i++) {
        if (expression[i] == '(') {
            parenthesesCount++;
        } else if (expression[i] == ')') {
            parenthesesCount--;
        } else if (parenthesesCount == 0 && isOperator(expression[i])) {
            int precedence = (expression[i] == '-') ? 2 : (expression[i] == '^') ? 0 : 1;
            if (precedence < minPrecedence) {
                minPrecedence = precedence;
                minPrecedencePos = i;
            } else if (precedence == minPrecedence && minPrecedence != 2) {
                minPrecedencePos = i;
            }
        }
    }

    if (minPrecedencePos == -1) {
        if (expression[start] == '(' && expression[end] == ')') {
            root = buildLogicTree(expression, start + 1, end - 1);
        } else {
            root = createNode(expression[start]);
        }
    } else {
        root = createNode(expression[minPrecedencePos]);
        root->left = buildLogicTree(expression, start, minPrecedencePos - 1);
        root->right = buildLogicTree(expression, minPrecedencePos + 1, end);
    }

    return root;
}

/* Postorder traversal (LRV) */
void postorder(TreeNode* root) {
    if (root) {
        postorder(root->left);
        postorder(root->right);
        printf("%c", root->data);
    }
}

/* Build the logic tree */
TreeNode* logicTree(char* expression) {
    int len = strlen(expression);
    return buildLogicTree(expression, 0, len - 1);
}

int main() {
    char expression[100];
    TreeNode* root;

    while (1) {
        scanf("%s", expression);

        if (strcmp(expression, "0") == 0) {
            printf("quit\n");
            break;
        }

        root = logicTree(expression);
        postorder(root);
        printf("\n");
    }

    return 0;
}
