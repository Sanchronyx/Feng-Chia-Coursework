#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX 1000

typedef struct Node {
    char data[MAX];
    struct Node *left, *right;
} Node;

Node* InsertNode(Node *root, char *data){
    if (root == NULL){
        Node *new = (Node*)malloc(sizeof(Node));
        strcpy( new->data, data);
        new->left = new->right = NULL;
        root = new;
    }
    else if (strcmp(data, root->data) < 0) root->left = InsertNode(root->left, data);
    else if (strcmp(data, root->data) > 0) root -> right = InsertNode(root->right, data);
    return root;
}

void Preorder(Node* root){
    if (root == NULL) return;
    printf("%s ", root->data);
    Preorder(root->left);
    Preorder(root->right);
}

void Inorder(Node* root){
    if (root == NULL) return;
    Inorder(root->left);
    printf("%s ", root->data);
    Inorder(root->right);
}

void Postorder(Node* root){
    if (root == NULL) return;
    Postorder(root->left);
    Postorder(root->right);
    printf("%s ", root->data);
}

int main(void){
    Node *root = NULL;
    char *string = (char*)malloc(MAX * sizeof(string));
    char *deliminator = " \n", *token;
    printf("Enter the sentence: ");
    fgets(string, MAX, stdin);
    string[strcspn(string, "\n")] = '\0';
    token = strtok(string, deliminator);
    while (token != NULL){
        root = InsertNode(root, token);
        token = strtok(NULL, deliminator);
    }
    printf("Preorder: ");
    Preorder(root);
    printf("\nInorder: ");
    Inorder(root);
    printf("\nPostorder: ");
    Postorder(root);
    free (root), free(string);
    return 0;
}