#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

#define MAX 100

int main(void){
    char *ptr, *ptr1, *ptr2, token1[] = "x", token2[] = "^", token3[] = "\n", input[MAX];
    char output[MAX][MAX], variable, backup1[MAX], backup2[MAX];
    bool quit = false;
    int check = 0, coeff1 = 0, coeff2 = 0;
    while(!quit){
        fgets(input, sizeof(input), stdin);
        if (sscanf(input, "%d", &check) == 1){
            if (check == 0){
                printf("quit");
                quit = true;
                break;  
            }
        }
        int len = strlen(input), index = 0;
        if (input[len-1] == '\n')input[len-1] = '\0';
        strcpy(backup1, input);
        strcpy(backup2, input);

        for (int i = 0; i < len; i++){
            if (input[i] == token1[0])variable = input[i];
        }
        ptr = strtok(input, token1);
        int len1 = strlen(ptr);
        sscanf(ptr, "%d", &coeff1);
        printf("%d\n", coeff1);
        printf("%c\n", variable);
        for (int i = 0; i < len; i++){
            if (input[i] == token2[0])check = i;
        }
        char new[MAX];
        for (int i = len - check; i < check; i++){
            new[i] = input[i];
            printf("%c"), new[i];
        }
        
        // for (int i = 0; i < index; i++){
        //     printf("%s", output[i]);
        //     if (i < index-1)printf(", ");
        // }
        printf("\n");
    }
    return 0;
}