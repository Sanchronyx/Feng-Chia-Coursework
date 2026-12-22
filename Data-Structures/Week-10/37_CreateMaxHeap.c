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

element pop(int *n) {
    /* delete element with the highest priority from the heap */
    int parent, child;
    element item, temp;
    if (*n == 0) {
        fprintf(stderr, "The heap is empty\n");
        exit(EXIT_FAILURE);
    }      
    item = heap[0];  /* Save value of the element with the highest priority */
    /* Use last element in heap to adjust heap */
    temp = heap[(*n) - 1];
    (*n)--;
    parent = 0; 
    child = 1;
    while (child <= *n) {
        /* Find the larger child of the current parent */
        if ((child < *n) && (heap[child].priority < heap[child + 1].priority))
            child++;
        if (temp.priority >= heap[child].priority)
            break;
        heap[parent] = heap[child]; // Move child to upper level
        parent = child; // Move to the next lower level
        child = 2 * parent + 1;
    }
    heap[parent] = temp;
    return item;
}

void swap(element *a, element *b) {
    element temp = *a;
    *a = *b;
    *b = temp;
}

void max_heapify(int i, int n) {
    int left = 2 * i + 1;
    int right = 2 * i + 2;
    int largest = i;

    if (left < n && heap[left].priority > heap[largest].priority)
        largest = left;
    if (right < n && heap[right].priority > heap[largest].priority)
        largest = right;

    if (largest != i) {
        swap(&heap[i], &heap[largest]);
        max_heapify(largest, n);
    }
}

void build_max_heap() {
    for (int i = num_elements / 2 - 1; i >= 0; i--)
        max_heapify(i, num_elements);
}

void createHeap() {
    if (num_elements == 0) {
        printf("No Data\n");
        return;
    }
    build_max_heap();
    int max_display = (num_elements < 3) ? num_elements : 3; // Determine how many elements to display
    for (int i = 0; i < max_display; i++){
        printf("%d", heap[i].priority); // Print the priority number first
        if (i < max_display-1)printf(" ");
    }
    printf("\n");
    for (int i = 0; i < max_display; i++) {
        element top_element = pop(&num_elements); // Remove the top element from the heap
        printf("%d\n", top_element.priority); // Print the priority number first
        printf("%s, %s, %s, %s\n", top_element.who, top_element.what, top_element.when, top_element.where); // Then print the details
    }
}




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
    } else {
        for (int j = i + 1; j < num_elements; j++) {
            printf("%d", heap[j].priority);
            if (j < num_elements - 1) printf(" ");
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
            case 3:
                createHeap();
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
