#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <time.h>

#define MAX 100
#define MAX_RANDOM 25

typedef struct Node {
    int data;
    struct Node *next;
} Node;

typedef Node *NodePTR;

void printList(NodePTR head){
    NodePTR current = head;
    double sum = 0, average = 0, count = 0;
    printf("Organized List of Random Numbers:\n");
    while (current != NULL){
        printf("%d", current->data);
        sum += current->data;
        count++;
        if (current->next != NULL)printf(" -> ");
        current = current->next;
    }
    average = sum / count;
    printf("\nSum: %.lf\nAverage: %.02lf", sum, average);
}

void bubbleSort(NodePTR head){
    NodePTR current = head;
    int i = 0, j = 0;
    bool flag = false;
    for (i = 0; i < MAX_RANDOM; i++){
        flag = false;
        current = head;
        for (j = 0; j < MAX_RANDOM - i - 1; j++){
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

int main(void){
    srand(time(NULL));
    NodePTR current = NULL, head = NULL;
    int i = 0;
    for (i = 0; i < MAX_RANDOM; i++){
        NodePTR list = (NodePTR)malloc(sizeof(Node));
        list->data = rand() % 100;
        list->next = NULL;
        if (i == 0)head = list;
        else current->next = list;
        current = list;
    }
    bubbleSort (head);
    printList(head);
    return 0;
}