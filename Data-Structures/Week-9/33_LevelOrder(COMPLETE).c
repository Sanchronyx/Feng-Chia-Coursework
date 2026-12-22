#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX 1000

// Definition of the node structure for the expression tree
typedef struct node *treePointer;
typedef struct node {
    char value;
    treePointer leftChild, rightChild;
} node;

// Function to create a new tree node
treePointer createNode(char value) {
    treePointer newNode = (treePointer)malloc(sizeof(node));
    newNode->value = value;
    newNode->leftChild = NULL;
    newNode->rightChild = NULL;
    return newNode;
}

// Function to determine operator precedence
int opPrecedence(char op) {
    if (op == 'v') return 1;
    if (op == '^') return 2;
    if (op == '-') return 3;  // Treat unary minus with the highest precedence for this context
    return 0;
}

// Function to check if a character is an operator
int isOperator(char c) {
    return c == 'v' || c == '^' || c == '-';
}

// Function to build the expression tree
treePointer buildExprTree(char *expr, int start, int end) {
    if (start > end)
        return NULL;

    int least = 999;
    int lps = -1;
    int count = 0;

    for (int i = end; i >= start; i--) {
        if (expr[i] == '(')
            count++;
        else if (expr[i] == ')')
            count--;
        else if (!count && isOperator(expr[i])) {
            int precedence = opPrecedence(expr[i]);
            if (precedence <= least) {
                least = precedence;
                lps = i;
            }
        }
    }

    if (lps == -1) {
        if (expr[start] == '(' && expr[end] == ')')
            return buildExprTree(expr, start + 1, end - 1);
        else
            return createNode(expr[start]);
    }

    treePointer root = createNode(expr[lps]);
    root->leftChild = buildExprTree(expr, start, lps - 1);
    root->rightChild = buildExprTree(expr, lps + 1, end);
    return root;
}

// Function to print the tree in level order
void printLevelOrder(treePointer root) {
    if (!root) return;
    treePointer queue[MAX];
    int front = 0, rear = 0;
    queue[rear++] = root;
    while (front < rear) {
        treePointer current = queue[front++];
        printf("%c", current->value);
        if (current->leftChild) queue[rear++] = current->leftChild;
        if (current->rightChild) queue[rear++] = current->rightChild;
    }
    printf("\n");
}

// Preorder traversal (VLR)
void preorder(treePointer root) {
    if (root) {
        printf("%c ", root->value);
        preorder(root->leftChild);
        preorder(root->rightChild);
    }
}

// Postorder traversal (LRV)
void postorder(treePointer root) {
    if (root) {
        postorder(root->leftChild);
        postorder(root->rightChild);
        printf("%c ", root->value);
    }
}

int main(void) {
    char input[MAX];
    while (1) {
        scanf("%s", input);
        if (strcmp(input, "0") == 0) {
            printf("quit\n");
            break;
        }
        int len = strlen(input);
        treePointer root = buildExprTree(input, 0, len - 1);
        if (root) { // Check if tree was created successfully
            printLevelOrder(root);
        } else {
            printf("Error: Invalid expression\n");
        }
    }
    return 0;
}
