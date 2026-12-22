#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

// Define the maximum size for the array
#define MAX_SIZE 10000

void *insertion_sort(void *params); // Function prototype for sorting threads
void merge_arrays(int start1, int end1, int start2, int end2); // Function to merge two sorted parts

int list[MAX_SIZE];  // The array to be sorted
int size;            // Size of the array

// Structure to pass parameters to threads
typedef struct {
    int from_index;
    int to_index;
} parameters;

int main() {
    int i;

    // Prompt user to input the size of the array
    printf("Enter the size of the array: " );
    scanf("%d", &size);

    if (size <= 0 || size > MAX_SIZE) {
        printf("Invalid size! Please run the program again.\n");
        return 1;
    }

    // Generate random numbers to fill the array
    printf("Generated Array:\n");
    for (i = 0; i < size; i++) {
        list[i] = rand() % 100; // Random numbers between 0 and 99
        printf("%d ", list[i]);
    }
    printf("\n");

    // Start timing
    clock_t starttime, endtime;
    starttime = clock();

    pthread_t threads[2]; // Two threads for sorting

    // Thread 1: Sort the first half of the array
    parameters *data1 = (parameters *)malloc(sizeof(parameters));
    data1->from_index = 0;
    data1->to_index = size / 2 - 1;
    printf("\nThe array received by thread 1:\n");
    for (i = data1->from_index; i <= data1->to_index; i++) {
        printf("The array received is: %d\n", list[i]);
    }
    pthread_create(&threads[0], NULL, insertion_sort, data1);

    // Thread 2: Sort the second half of the array
    parameters *data2 = (parameters *)malloc(sizeof(parameters));
    data2->from_index = size / 2;
    data2->to_index = size - 1;
    printf("\nThe array received by thread 2:\n");
    for (i = data2->from_index; i <= data2->to_index; i++) {
        printf("The array received is: %d\n", list[i]);
    }
    pthread_create(&threads[1], NULL, insertion_sort, data2);

    // Wait for both threads to finish
    pthread_join(threads[0], NULL);
    pthread_join(threads[1], NULL);

    // Merge the sorted halves
    merge_arrays(0, size / 2 - 1, size / 2, size - 1);

    // End timing
    endtime = clock();

    // Display the final sorted array
    printf("\nThe final sorted array is:\n");
    FILE *file = fopen("student.txt", "w"); // Open file for writing with the student number as the file name
    if (file == NULL) {
        printf("Error opening file for writing.\n");
        return 1;
    }

    for (i = 0; i < size; i++) {
        printf("The final resulting array is: %d\n", list[i]); // Print to console
        fprintf(file, "%d\n", list[i]); // Write to file in vertical format
    }

    // Print the time taken
    printf("\nTime taken: %f seconds\n", (double)(endtime - starttime) / CLOCKS_PER_SEC);
    fprintf(file, "Time taken: %f seconds\n", (double)(endtime - starttime) / CLOCKS_PER_SEC); // Save time to file

    fclose(file); // Close the file
    printf("\nResults saved to student.txt\n");

    return 0;
}

// Function for Insertion Sort
void *insertion_sort(void *params) {
    parameters *p = (parameters *)params;
    int start = p->from_index;
    int end = p->to_index;

    for (int i = start + 1; i <= end; i++) {
        int key = list[i];
        int j = i - 1;

        // Move elements of list[start..i-1] that are greater than key
        // to one position ahead of their current position
        while (j >= start && list[j] > key) {
            list[j + 1] = list[j];
            j--;
        }
        list[j + 1] = key;
    }

    // Display the sorted portion of the array
    printf("\nThe sorted array by thread:\n");
    for (int i = start; i <= end; i++) {
        printf("The sorted array is: %d\n", list[i]);
    }

    free(p); // Free the dynamically allocated memory
    pthread_exit(0);
}

// Function to merge two sorted parts of the array
void merge_arrays(int start1, int end1, int start2, int end2) {
    int temp[MAX_SIZE];
    int i = start1, j = start2, k = 0;

    // Merge the two parts into a temporary array
    while (i <= end1 && j <= end2) {
        if (list[i] <= list[j]) {
            temp[k++] = list[i++];
        } else {
            temp[k++] = list[j++];
        }
    }

    // Copy remaining elements from the first part
    while (i <= end1) {
        temp[k++] = list[i++];
    }

    // Copy remaining elements from the second part
    while (j <= end2) {
        temp[k++] = list[j++];
    }

    // Copy the merged array back to the original list
    for (i = start1, k = 0; i <= end2; i++, k++) {
        list[i] = temp[k];
    }
}
