#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdbool.h>
#include <time.h>

#define MAX_CHAR 10

typedef struct Node {
    char data;
    struct Node *next;
} Node;

typedef Node *NodePTR;

NodePTR reverseList (NodePTR head){
    NodePTR current = head;
    NodePTR previous = NULL;
    NodePTR ahead = NULL;
    while (current != NULL){
        ahead = current->next;
        current->next = previous;
        previous = current;
        current = ahead;
    }
    return previous;
}

void printList(NodePTR head){
    NodePTR current = head;
    while (current != NULL){
        printf("%c", current->data);
        if (current->next != NULL)printf(" -> ");
        current = current->next;
    }
    printf("\n");
}

int main(void){
    srand(time(NULL));
    const char *characters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
    NodePTR head = NULL, current = NULL;
    for (int i = 0; i < MAX_CHAR; i++){
        int random = rand() % 52;
        NodePTR insert = (NodePTR)malloc(sizeof(Node));
        insert->data = characters[random];
        insert->next = NULL;
        if (i == 0){
            head = insert;
            current = head;
        }
        else current->next = insert;
        current = insert;
    }
    printList(head);
    head = reverseList(head);
    printList(head);
    return 0;
}