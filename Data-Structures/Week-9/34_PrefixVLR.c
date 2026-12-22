#include <stdio.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_EXPR_LEN 100

typedef struct Node {
    char value;
    struct Node *left, *right;
} Node;

Node *newNode(char c) {
    Node *temp = (Node *)malloc(sizeof(Node));
    temp->value = c;
    temp->left = temp->right = NULL;
    return temp;
}

int opPrecedence(char op) {
    if (op == 'v' || op == 'V') return 1;
    if (op == '^') return 2;
    else return 3;
}

bool isOperator(char c) {
    return c == 'v' || c == '^' || c == '-';
}

Node *buildExprTree(char *expr, int start, int end) {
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
            return newNode(expr[start]);
    }

    Node *root = newNode(expr[lps]);
    root->left = buildExprTree(expr, start, lps - 1);
    root->right = buildExprTree(expr, lps + 1, end);
    return root;
}

void preorder(Node *root) {
    if (root == NULL)
        return;

    printf("%c", root->value); // Print the current node

    preorder(root->left); // Traverse left subtree

    preorder(root->right); // Traverse right subtree
}


void printTree(Node *root) {
    if (!root)
        return;

    Node *queue[MAX_EXPR_LEN];
    int front = 0, rear = 0;
    queue[rear++] = root;

    while (front < rear) {
        Node *curr = queue[front++];
        printf("%c", curr->value);
        if (curr->left)
            queue[rear++] = curr->left;
        if (curr->right)
            queue[rear++] = curr->right;
    }
}

int main() {
    char string[MAX_EXPR_LEN];

    while (1){
        scanf("%s", string);
        int i = 0, len = strlen(string);
        if (isdigit(string[0])){
            printf("quit");
            break;
        }
        Node *root = buildExprTree(string, 0, len - 1);

        preorder(root);
        printf("\n");
    }
    return 0;
}
