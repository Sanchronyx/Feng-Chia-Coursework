#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdlib.h>

#define MAX 100

typedef struct polynomial {
    int coeff;
    int exp;
    char var;
    char xy;
} poly;

typedef struct function {
    char symbol;
    poly expression;
} func;

func oPoly[MAX];

void deconstruct(char *input) {
    char *ptr, token[] = {"+\\-"};
    int index = 0, len = strlen(input), i = 0;

    for (i = 0; i < len; i ++){
        if (input[i] == '-' || input[i] == '+')oPoly[index++].symbol = input[i];
    }
    index = 0;
    ptr = strtok(input, token);
    while (ptr != NULL) {
        if (strchr(ptr, 'x') || strchr(ptr, 'y')){
            if (strchr(ptr, '^')){
                if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
                    sscanf(ptr, "%d%c%c%d", &oPoly[index].expression.coeff, &oPoly[index].expression.var, &oPoly[index].expression.xy, &oPoly[index].expression.exp);
                }
            }
            else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
                sscanf(ptr, "%d%c", &oPoly[index].expression.coeff, &oPoly[index].expression.xy);
            }
        }
        else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
            sscanf(ptr, "%d", &oPoly[index].expression.coeff);
        }
        else {
            sscanf(ptr, "%c", &oPoly[index].expression.var);
        }
        index++;
        ptr = strtok(NULL, token);
    }

    for (int i = 0; i < index; i++) {
        printf("%c%d%c%c%d", oPoly[i].symbol, oPoly[i].expression.coeff, oPoly[i].expression.var, oPoly[i].expression.xy, oPoly[i].expression.exp);
        if (i < index - 1) printf(", ");
    }
    printf("\n");
}

int main(void) {
    char string[MAX];
    while (1) {
        memset(string, '\0', sizeof(string));
        scanf("%s", string);
        if (string[0] == '0') {
            printf("quit");
            break;
        }
        else deconstruct(string);
    }
    return 0;
}
