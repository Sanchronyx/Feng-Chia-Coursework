#include <stdio.h>
#include <stdlib.h>

#define MAX 100

typedef struct TreeNode {
    int data;
    struct TreeNode *left, *right;
}Tree;

Tree* insertNode(Tree *root, int data){
    if (root == NULL) {
        Tree *new = (Tree*)malloc(sizeof(Tree));
        new->data = data;
        new->left = NULL, new->right = NULL;
        root = new;
    }
    else if (root->data > data) root->left = insertNode(root->left, data);
    else if (root->data < data) root->right = insertNode(root->right, data);
    return root;
}

int treeDepth(Tree *root){
    int leftDepth = 0, rightDepth = 0;
    if (root == NULL)return 0;
    else {
        leftDepth = treeDepth(root->left);
        rightDepth = treeDepth(root->right);
        return (leftDepth > rightDepth ? leftDepth : rightDepth) + 1;
    }
}

int main(void){
    int max = 0, input = 0;
    Tree *root = NULL;
    printf("How many numbers would you like to enter? ");
    scanf("%d", &max);
    printf("Enter numbers: ");
    for (int i = 0; i < max; i++){
        scanf("%d", &input);
        root = insertNode(root, input);
    }
    printf("The maximum depth is: %d", treeDepth(root));
}