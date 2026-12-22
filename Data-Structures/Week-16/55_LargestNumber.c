#include <stdio.h>
#include <stdlib.h>

#define MAX_SIZE 1000

// Function to sort the array in ascending order
void sort_ascending(int arr[], int n) {
    int temp;
    for (int i = 0; i < n - 1; i++) {
        for (int j = i + 1; j < n; j++) {
            if (arr[i] > arr[j]) {
                temp = arr[i];
                arr[i] = arr[j];
                arr[j] = temp;
            }
        }
    }
}

// Function to find the ith element in the sorted sequence
int find_ith_in_sequence(int arr[], int n, int i) {
    if (i > n) {
        return -1; // signifies NULL
    }
    return arr[i - 1]; // Correctly fetch the ith element (1-based indexing)
}

int main() {
    int nums[MAX_SIZE];
    int n = 0;
    char command[10];
    int value;

    while (1) {
        scanf("%s", command);

        if (command[0] == 'i') {
            n = 0; // Reset the count
            while (scanf("%d", &value) && value != 0) {
                nums[n++] = value;
            }
            sort_ascending(nums, n);
        } else if (command[0] == 'f') {
            scanf("%d", &value);
            int result = find_ith_in_sequence(nums, n, value);
            if (result == -1) {
                printf("NULL\n");
            } else {
                printf("%d\n", result);
            }
        } else if (command[0] == '0') {
            printf("quit\n");
            break;
        }
    }

    return 0;
}
