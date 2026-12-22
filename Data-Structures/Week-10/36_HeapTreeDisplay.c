#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#define MAX_ELEMENTS 100
#define MAX_STRING_LEN 20

typedef struct {
    int priority;
    char who[MAX_STRING_LEN];
    char what[MAX_STRING_LEN];
    char when[MAX_STRING_LEN];
    char where[MAX_STRING_LEN];
} element;

element heap[MAX_ELEMENTS];
int num_elements = 0;

void get_schedule_element() {
    int priority = 0, i = 0;
    element new_element;
    bool check = false;
    scanf("%d", &priority);
    getchar();

    for (i = 0; i < num_elements; i++) {
        if (heap[i].priority == priority) {
            printf("KEY EXIST: %d ", priority);
            check = true;
            break;
        }
    }

    if (!check) {
        new_element.priority = priority;
        fgets(new_element.who, sizeof(new_element.who), stdin); 
        new_element.who[strcspn(new_element.who, "\n")] = 0; 

        fgets(new_element.what, sizeof(new_element.what), stdin); 
        new_element.what[strcspn(new_element.what, "\n")] = 0; 

        fgets(new_element.when, sizeof(new_element.when), stdin); 
        new_element.when[strcspn(new_element.when, "\n")] = 0; 

        fgets(new_element.where, sizeof(new_element.where), stdin); 
        new_element.where[strcspn(new_element.where, "\n")] = 0; 

        heap[num_elements++] = new_element;
        printf("OK\n");
    } 
    else {
        for (int j = i + 1; j < num_elements; j++) {
            printf("%d", heap[j].priority);
            if (j < num_elements - 1)printf(" ");
        }
        printf("\n");
        fgets(new_element.who, sizeof(new_element.who), stdin); 
        new_element.who[strcspn(new_element.who, "\n")] = 0; 

        fgets(new_element.what, sizeof(new_element.what), stdin); 
        new_element.what[strcspn(new_element.what, "\n")] = 0; 

        fgets(new_element.when, sizeof(new_element.when), stdin); 
        new_element.when[strcspn(new_element.when, "\n")] = 0; 

        fgets(new_element.where, sizeof(new_element.where), stdin); 
        new_element.where[strcspn(new_element.where, "\n")] = 0; 

        printf("New key: \n");
        scanf("%d", &new_element.priority);
        heap[num_elements++] = new_element;
        printf("OK\n");
    }
}



void display_data() {
    if (num_elements == 0) {
        printf("No Data\n");
        return;
    }

    for (int i = 0; i < num_elements; i++) {
        printf("%d\n%s, %s, %s, %s\n", heap[i].priority, heap[i].who, heap[i].what, heap[i].when, heap[i].where);
    }
}

int main() {
    int choice = 0;
    while (1) {
        scanf("%d", &choice);
        switch (choice) {
            case 1:
                get_schedule_element();
                break;
            case 2:
                display_data();
                break;
            case 0:
                printf("quit\n");
                return 0;
            default:
                printf("ERROR\n");
                break;
        }
    }
    return 0;
}