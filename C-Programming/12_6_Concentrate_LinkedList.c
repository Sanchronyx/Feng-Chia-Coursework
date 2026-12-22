#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#define MAX 100

typedef struct Node {
    char string[MAX];
    struct Node* next;
} Node;

typedef Node *NodePTR;

void concentrateList(Node *stringOne, Node *stringTwo){
    Node *alt = stringOne;
    while (alt->next != NULL){
        alt = alt->next;
    }
    alt -> next = stringTwo;
}

void printList (NodePTR string){
    NodePTR current = string;
    while (current != NULL){
        printf("%s", current->string);
        if (current -> next != NULL)printf(" -> ");
        current = current->next;
    }
}

int main(void){
    NodePTR headOne, currOne, headTwo, currTwo;
    currOne = headOne, currTwo = headTwo;
    int i = 0, qmax = 0;

    printf("Enter number of repititions for list one: ");
    scanf("%d", &qmax);
    for (i = 0; i < qmax; i++){
        Node *newNode = (Node*)malloc(sizeof(Node));
        scanf("%s", newNode->string);
        newNode->next = NULL;
        if (i == 0) headOne = newNode;
        else currOne->next = newNode;
        currOne = newNode;
    }

    printf("Enter number of repititions for list two: ");
    scanf("%d", &qmax);
    for (i = 0; i < qmax; i++){
        Node *newNode = (Node*)malloc(sizeof(Node));
        scanf("%s", newNode->string);
        newNode->next = NULL;
        if (i == 0) headTwo = newNode;
        else currTwo->next = newNode;
        currTwo = newNode;
    }

    printf("Linked List after Concentration: ");
    concentrateList (headOne, headTwo);
    printList (headOne);
    return 0;
}