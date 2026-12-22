#include <stdio.h>
#include <string.h>
#include <stdlib.h>

// Structure to store words and their frequencies
typedef struct {
    char word[100];
    int count;
} WordCount;

// Function to compare two words first by frequency (descending) then by lexicographical order (ascending)
int compare(const void *a, const void *b) {
    WordCount *wordA = (WordCount *)a;
    WordCount *wordB = (WordCount *)b;
    if (wordA->count == wordB->count) {
        return strcmp(wordA->word, wordB->word);
    }
    return wordB->count - wordA->count;
}

// Function to find the x most frequent words
void most_frequent_strings(char *input_string, int x) {
    WordCount wordCounts[1000];
    int wordIndex = 0;
    char *token;
    int i;

    // Tokenize the input string
    token = strtok(input_string, " ");
    while (token != NULL) {
        // Check if the word is already in the array
        int found = 0;
        for (i = 0; i < wordIndex; i++) {
            if (strcmp(wordCounts[i].word, token) == 0) {
                wordCounts[i].count++;
                found = 1;
                break;
            }
        }
        // If the word is not found, add it to the array
        if (!found) {
            strcpy(wordCounts[wordIndex].word, token);
            wordCounts[wordIndex].count = 1;
            wordIndex++;
        }
        token = strtok(NULL, " ");
    }

    // Sort the words by frequency and lexicographical order
    qsort(wordCounts, wordIndex, sizeof(WordCount), compare);

    // Print the x most frequent words
    for (i = 0; i < x; i++) {
        if (i > 0) printf(" ");
        printf("%s", wordCounts[i].word);
    }
    printf("\n");
}

int main() {
    char input1[] = "aa aa bb bb bb cc cc cc aa";
    char input2[] = "abc bcd bbd abc bcd bbd adc adc";
    char input3[] = "I love DS I love DS I don’t love DS";
    char input4[] = "a a a a a a a a a a a b b b b c";

    most_frequent_strings(input1, 2);
    most_frequent_strings(input2, 2);
    most_frequent_strings(input3, 3);
    most_frequent_strings(input4, 1);

    printf("quit\n");

    return 0;
}
