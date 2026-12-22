#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Structure to hold element and its frequency
typedef struct {
    int value;
    int frequency;
} ElementFreq;

// Function to compare two elements based on their values for qsort
int compare(const void *a, const void *b) {
    return (*(ElementFreq *)a).value - (*(ElementFreq *)b).value;
}

// Function to compare two elements based on their frequencies for qsort
int compare_freq(const void *a, const void *b) {
    return (*(ElementFreq *)b).frequency - (*(ElementFreq *)a).frequency;
}

// Function to find the x most frequent elements
void most_frequent_elements(int *nums, int n, int x) {
    int i, j, max_freq = 0;
    int freq[1001] = {0};  // Assuming elements are within the range 0 to 1000

    // Step 1: Count frequencies
    for (i = 0; i < n; ++i) {
        freq[nums[i]]++;
        if (freq[nums[i]] > max_freq) {
            max_freq = freq[nums[i]];
        }
    }

    // Step 2: Prepare ElementFreq array
    ElementFreq *elements = (ElementFreq *)malloc((n + 1) * sizeof(ElementFreq));
    int count = 0;
    for (i = 0; i <= 1000; ++i) {
        if (freq[i] > 0) {
            elements[count].value = i;
            elements[count].frequency = freq[i];
            count++;
        }
    }

    // Step 3: Sort elements by frequency
    qsort(elements, count, sizeof(ElementFreq), compare_freq);

    // Ensure we don't access more elements than available
    if (x > count) {
        x = count;
    }

    // Step 4: Collect the x most frequent elements
    ElementFreq *result = (ElementFreq *)malloc(x * sizeof(ElementFreq));
    for (i = 0; i < x; ++i) {
        result[i] = elements[i];
    }

    // Step 5: Sort the result by value
    qsort(result, x, sizeof(ElementFreq), compare);

    // Step 6: Print the result
    for (i = 0; i < x; ++i) {
        if (i > 0) {
            printf(" ");
        }
        printf("%d", result[i].value);
    }
    printf("\n");

    free(elements);
    free(result);
}

int main() {
    char input[1000];
    while (fgets(input, sizeof(input), stdin)) {
        // Trim newline character if present
        input[strcspn(input, "\n")] = 0;

        if (strcmp(input, "0") == 0) {
            printf("quit\n");
            break;
        }

        int nums[1000];
        int n = 0, x;
        char *token = strtok(input, ",");
        char *num_str = token;
        char *x_str = strtok(NULL, ",");

        if (num_str && x_str) {
            token = strtok(num_str, " ");
            while (token) {
                nums[n++] = atoi(token);
                token = strtok(NULL, " ");
            }
            x = atoi(x_str);
            most_frequent_elements(nums, n, x);
        }
    }

    return 0;
}
