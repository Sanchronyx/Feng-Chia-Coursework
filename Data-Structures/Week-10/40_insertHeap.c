#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <ctype.h>

#define MAX_ELEMENTS 100
#define MAX_STRING_LEN 20
#define MAX_DISPLAY_ELEMENTS 100

typedef struct {
    int priority;
    char who[MAX_STRING_LEN];
    char what[MAX_STRING_LEN];
    char when[MAX_STRING_LEN];
    char where[MAX_STRING_LEN];
} element;

element heap[MAX_ELEMENTS];
element display_heap[MAX_DISPLAY_ELEMENTS];
element backup_heap[MAX_ELEMENTS]; // Added backup heap
int num_elements = 0, count_backup = 0;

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
        backup_heap[count_backup++] = new_element; // Update backup heap
        printf("OK\n");
    } else {
        for (int j = i + 1; j < num_elements; j++) {
            printf("%d", heap[j].priority);
            if (j < num_elements) printf(" ");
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
        backup_heap[count_backup++] = new_element; // Update backup heap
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
        display_heap[i] = heap[i];
    }
}

void printHeap() {
    if (count_backup == 0) {
        printf("No Data\n");
        return;
    }

    // Bubble sort the backup heap based on priority (from highest to smallest)
    for (int i = 0; i < count_backup - 1; i++) {
        for (int j = 0; j < count_backup - i - 1; j++) {
            if (backup_heap[j].priority < backup_heap[j + 1].priority) {
                // Swap elements if they are in the wrong order
                element temp = backup_heap[j];
                backup_heap[j] = backup_heap[j + 1];
                backup_heap[j + 1] = temp;
            }
        }
    }

    // Print the sorted backup heap
    for (int i = 0; i < count_backup; i++){
        printf("%d", backup_heap[i].priority);
        if (i < count_backup-1)printf(" ");
    }
    printf("\n");
    for (int i = 0; i < count_backup; i++) {
        printf("%d\n", backup_heap[i].priority);
        printf("%s, %s, %s, %s\n", backup_heap[i].who, backup_heap[i].what, backup_heap[i].when, backup_heap[i].where);
    }
}

void popHeap() {
    if (count_backup == 0) {
        printf("No Data\n");
        return;
    }

    // Find the index of the highest priority element
    int max_index = 0;
    for (int i = 1; i < count_backup; i++) {
        if (backup_heap[i].priority > backup_heap[max_index].priority) {
            max_index = i;
        }
    }

    // Print the popped element
    printf("%d\n", backup_heap[max_index].priority);
    printf("%s, %s, %s, %s\n", backup_heap[max_index].who, backup_heap[max_index].what, backup_heap[max_index].when, backup_heap[max_index].where);

    // Remove the popped element by shifting elements in the backup heap
    for (int i = max_index; i < count_backup - 1; i++) {
        backup_heap[i] = backup_heap[i + 1];
    }
    count_backup--;
}

void pushElement(element item, int *n) {
    if (*n >= MAX_ELEMENTS) {
        printf("Heap is full\n");
        return;
    }

    // Add the new element to the backup heap
    backup_heap[*n] = item;
    (*n)++;

    // Bubble sort the backup heap based on priority (from highest to smallest)
    for (int i = 0; i < *n - 1; i++) {
        for (int j = 0; j < *n - i - 1; j++) {
            if (backup_heap[j].priority < backup_heap[j + 1].priority) {
                // Swap elements if they are in the wrong order
                element temp = backup_heap[j];
                backup_heap[j] = backup_heap[j + 1];
                backup_heap[j + 1] = temp;
            }
        }
    }

    // Display the updated heap priorities with associated information
    for (int i = 0; i < *n; i++){
        printf("%d", backup_heap[i].priority);
        if (i < *n - 1)printf(" ");
    }
    printf("\n");
    for (int i = 0; i < *n; i++) {
        printf("%d\n%s, %s, %s, %s\n", backup_heap[i].priority, backup_heap[i].who, backup_heap[i].what, backup_heap[i].when, backup_heap[i].where);
    }
}


int main() {
    int choice = 0;
    bool cl = false;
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
            case 4:
                printHeap();
                break;
            case 5:
                popHeap();
                break;
            case 6:
            {
                element new_element;
                scanf("%d", &new_element.priority);
                getchar();
                fgets(new_element.who, sizeof(new_element.who), stdin);
                new_element.who[strcspn(new_element.who, "\n")] = 0;
                if (new_element.who[0] == 'w') {
                new_element.who[0] = toupper(new_element.who[0]);
                }
                fgets(new_element.what, sizeof(new_element.what), stdin);
                new_element.what[strcspn(new_element.what, "\n")] = 0;
                fgets(new_element.when, sizeof(new_element.when), stdin);
                new_element.when[strcspn(new_element.when, "\n")] = 0;
                fgets(new_element.where, sizeof(new_element.where), stdin);
                new_element.where[strcspn(new_element.where, "\n")] = 0;
                pushElement(new_element, &count_backup);
                break;
            }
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
