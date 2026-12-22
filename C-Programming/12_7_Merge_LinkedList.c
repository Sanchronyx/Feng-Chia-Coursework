#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdbool.h>

#define MAX 100

typedef struct Node {
    int data;
    struct Node* next;
} Node;

typedef Node *NodePTR;

void bubbleSort(NodePTR head, int length){
    NodePTR current = head;
    int i = 0, j = 0;
    bool flag = false;
    for (i = 0; i < length; i++){
        flag = false;
        current = head;
        for (j = 0; j < length - i - 1; j++){
            NodePTR ptrOne = current, ptrTwo = current->next;
            if (ptrOne -> data > ptrTwo -> data){
                int temp = ptrOne->data;
                ptrOne->data = ptrTwo ->data;
                ptrTwo->data = temp;
                flag = true;
            }
            current = current->next;
        }
        if (flag == false)break;
    }
}

NodePTR mergeList (NodePTR headOne, NodePTR headTwo){
    NodePTR mergeHead = NULL;
    if (headOne -> data < headTwo -> data){
        mergeHead = headOne;
        headOne = headOne->next;
    }
    else {
        mergeHead = headTwo;
        headTwo = headTwo->next;
    }
    NodePTR current = mergeHead;

    while (headOne != NULL && headTwo != NULL){
        if (headOne->data < headTwo->data){
            current->next = headOne;
            headOne = headOne->next;
        }
        else {
            current->next = headTwo;
            headTwo = headTwo->next;
        }
        current = current->next;
    }
    if (headOne != NULL)current->next = headOne;
    else if (headTwo != NULL) current->next = headTwo;

    return mergeHead;
}

void printList (NodePTR Head){
    NodePTR current = Head;
    while (current != NULL){
        printf("%d", current->data);
        if (current -> next != NULL)printf(" -> ");
        current = current->next;
    }
}

int main(void){
    NodePTR headOne = NULL, currentOne = NULL, headTwo = NULL, currentTwo = NULL;
    int maxOne = 0, maxTwo = 0, i = 0;

    printf("Enter the length of linked list one: ");
    scanf("%d", &maxOne);
    printf("Enter your first list of integers: ");
    for (i = 0; i < maxOne; i++){
        NodePTR newNode = (NodePTR)malloc(sizeof(Node));
        scanf("%d", &newNode->data);
        newNode -> next = NULL;
        if (i == 0) headOne = newNode;
        else currentOne->next = newNode;
        currentOne = newNode;
    }

    printf("Enter the length of linked list two: ");
    scanf("%d", &maxTwo);
    printf("Enter your second list of integers: ");
    for (i = 0; i < maxTwo; i++){
        NodePTR newNode = (NodePTR)malloc(sizeof(Node));
        scanf("%d", &newNode -> data);
        newNode -> next = NULL;
        if (i == 0)headTwo = newNode;
        else currentTwo->next = newNode;
        currentTwo = newNode;
    }
    NodePTR mergedList = mergeList (headOne, headTwo);
    bubbleSort (mergedList, maxOne+maxTwo);
    printf("Merged List of Integers are: ");
    printList (mergedList);

}