#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_PN 7
#define MAX 3

static char *phone_letters[] = {"", "", "ABC", "DEF", "GHI", "JKL", "MNO", "PRS", "TUV", "WXY"};
FILE *phone_words;

void generateWords(char *prefix, int *phone_number, int index) {
    if (index == MAX_PN) {
        prefix[index] = '\0';
        fprintf(phone_words, "%s\n", prefix);
        return;
    }

    char *letters = phone_letters[phone_number[index]]; 
    for (int i = 0; i < strlen(letters); i++) {
        prefix[index] = letters[i];
        generateWords(prefix, phone_number, index + 1);
    }
}

int main(void){
    phone_words = fopen("phone_words.txt", "w");
    printf("Enter a 7 digit phone number (Do not enter 0 or 1): ");
    int phone_number[MAX_PN];
    for (int i = 0; i < MAX_PN; i++){
        scanf("%1d", &phone_number[i]);
    }
    char *prefix = (char*)malloc((MAX_PN + 1) * sizeof(char));
    generateWords(prefix, phone_number, 0);
    fclose (phone_words);
    free(prefix);
    return 0; 
}