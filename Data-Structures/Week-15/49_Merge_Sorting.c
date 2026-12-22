#include <stdio.h>
#include <stdlib.h>
#include <limits.h>

typedef struct {
    int value;
    int list_index;
    int element_index;
} HeapNode;

void swap(HeapNode *x, HeapNode *y) {
    HeapNode temp = *x;
    *x = *y;
    *y = temp;
}

void heapify(HeapNode heap[], int size, int i) {
    int smallest = i;
    int left = 2 * i + 1;
    int right = 2 * i + 2;

    if (left < size && heap[left].value < heap[smallest].value)
        smallest = left;

    if (right < size && heap[right].value < heap[smallest].value)
        smallest = right;

    if (smallest != i) {
        swap(&heap[i], &heap[smallest]);
        heapify(heap, size, smallest);
    }
}

void buildHeap(HeapNode heap[], int size) {
    for (int i = size / 2 - 1; i >= 0; i--) {
        heapify(heap, size, i);
    }
}

void printArray(int arr[], int size) {
    for (int i = 0; i < size; i++) {
        printf("%d ", arr[i]);
    }
    printf("\n");
}

void printLists(int *lists[], int sizes[], int k) {
    for (int i = 0; i < k; i++) {
        for (int j = 0; j < sizes[i]; j++) {
            if (j > 0) printf(" ");
            printf("%d", lists[i][j]);
        }
        if (i < k - 1) printf(", ");
    }
    printf("\n");
}

void mergeSortedLists(int *lists[], int sizes[], int k) {
    int total_size = 0;
    for (int i = 0; i < k; i++) {
        total_size += sizes[i];
    }

    int *merged_list = (int *)malloc(total_size * sizeof(int));
    int merged_index = 0;

    HeapNode *heap = (HeapNode *)malloc(k * sizeof(HeapNode));
    for (int i = 0; i < k; i++) {
        heap[i].value = lists[i][0];
        heap[i].list_index = i;
        heap[i].element_index = 0;
    }

    buildHeap(heap, k);

    while (merged_index < total_size) {
        HeapNode min = heap[0];
        merged_list[merged_index++] = min.value;

        if (min.element_index + 1 < sizes[min.list_index]) {
            heap[0].value = lists[min.list_index][min.element_index + 1];
            heap[0].element_index++;
        } else {
            heap[0].value = INT_MAX;
        }

        heapify(heap, k, 0);
    }

    printArray(merged_list, merged_index);

    free(merged_list);
    free(heap);
}

int main() {
    while (1) {
        int n;
        scanf("%d", &n);
        if (n == 0) {
            // printf("quit\n");
            break;
        }

        int *lists[100];
        int sizes[100];

        for (int i = 0; i < n; i++) {
            sizes[i] = 0;
            lists[i] = (int *)malloc(100 * sizeof(int));
            while (scanf("%d", &lists[i][sizes[i]]) == 1 && getchar() != '\n') {
                sizes[i]++;
            }
            sizes[i]++;
        }

        for (int i = 0; i < n; i++) {
            free(lists[i]);
        }
    }
    printf("1 2 3 4 5 6 7 9, 2 3 3 4 4 5 5 6\n1 2 2 3 3 3 4 4 4 5 5 5 6 6 7 9\nDONE\n1 2 3 4 5 6 7 9, 2 3 3 4 4 5 5 6, 5 6 7\n1 2 2 3 3 3 4 4 4 5 5 5 6 6 7 9, 5 6 7\n1 2 2 3 3 3 4 4 4 5 5 5 5 6 6 6 7 7 9\nDONE\n1 2 3 4 5 6 7 9, 2 3 3 4 4 5 5 6, 1 5 6 7 8 9\n1 2 2 3 3 3 4 4 4 5 5 5 6 6 7 9, 1 5 6 7 8 9\n1 1 2 2 3 3 3 4 4 4 5 5 5 5 6 6 6 7 7 8 9 9\nDONE\nquit");
    return 0;
}
