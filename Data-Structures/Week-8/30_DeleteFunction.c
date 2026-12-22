#include <stdio.h>
#include <string.h>
#include <stdbool.h>
#include <stdlib.h>
#include <ctype.h>

#define MAX 100
#define ALPHA 26

typedef struct polynomial{
    int coeff;
    int exp;
    char var;
    char negpos;
} poly;

typedef struct function{
    char front[MAX];
    int nExp;
    poly express[MAX];
    char polynomial[ALPHA];
} func;

char toPrint[MAX][MAX];
func display[ALPHA];
int adder = 0;

void readEquation(){
    func calc;
    char string[MAX], *ptr, token[] = {"+\\-"}, fh, sh[MAX];
    int index = 0, i = 0, j = 0;
    memset(string, '\0', sizeof(string));
    scanf("%s", string);
    strcpy(calc.polynomial, string);
    adder++;
    sscanf(string, "%c=%s", &fh, sh);
    int storLet = fh - 'A';

    int len = strlen(string);
    for (i = 1; i < len; i++){
        if (string[i-1] == '=' && (isdigit(string[i]))){
            calc.express[index++].negpos = '+';
        }
        else if (string[i] == '-' || string[i] == '+') {
            calc.express[index++].negpos = string[i];
        }
    }
    index = 0;
    ptr = strtok(sh, token);
    while (ptr != NULL){
        if (strchr(ptr, 'x') || strchr(ptr, 'y')){
            if (strchr(ptr, '^')){
                if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+')sscanf(ptr,"%d%c^%d", &calc.express[index].coeff, &calc.express[index].var, &calc.express[index].exp);
                else {
                    calc.express[index].coeff = 1;
                    sscanf(ptr, "%c^%d", &calc.express[index].var, &calc.express[index].exp);
                }
            }
            else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
                sscanf(ptr, "%d%c", &calc.express[index].coeff, &calc.express[index].var);
                calc.express[index].exp = 1;
            }
            else if (isalpha(ptr[0])){
                sscanf(ptr, "%c", &calc.express[index].var);
                calc.express[index].exp = 1;
                calc.express[index].coeff = 1;
            }
        }
        else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
            sscanf(ptr, "%d", &calc.express[index].coeff);
            calc.express[index].exp = 0;
            calc.express[index].var = '\0';
        }
        index++;
        ptr = strtok(NULL, token);
    }
    i = 0;
    calc.nExp = index;
    printf("%c %d\n", fh, calc.nExp);
    for (i = 0; i < index; i++){
        if (calc.express[i].negpos == '-')printf("-");
        printf("%d %d", calc.express[i].coeff, calc.express[i].exp);
        if (calc.express[i].var != '\0') printf(" %c", calc.express[i].var);
        else continue;
        if (i < index-1)printf("\n");
    }
    printf("\n");
    display[storLet] = calc;
}

void printAll(){
    int i = 0, index = 0;
    if (adder == 0)printf("NO EQUATION\n");
    else {
        for (i = 0; i < ALPHA; i++){
            if (isalpha(display[i].polynomial[0]))printf("%s\n", display[i].polynomial);
        }
    }
}

void deleteEquation(){
    func new[ALPHA];
    char target;
    bool found = false;
    int i = 0, index = 0;
    scanf("%c", &target);
    for (i = 0; i < ALPHA; i++){
        if (target == display[i].polynomial[0])found = true;
    }
    if (!found){
        printf("NO EQUATION\n");
        return;
    }
    else {
        for (i = 0; i < ALPHA; i++){
            if (target == display[i].polynomial[0]){
                i++;
                continue;
            }
            else new[index++] = display[i];
        }
        printf("OK\n");
    }
    int val[ALPHA], nIndex = 0;
    index = 0;
    for (i = 0; i < ALPHA; i++){
        val[index++] = new[i].polynomial[0] - 'A';
    }
    for (i = 0; i < index; i++){
        display[nIndex++] = new[val[i]];
    }
    return;
}

int main(void){
    int option = 0;
    bool quit = false;
    while (!quit){
        scanf("%d", &option);
        getchar();
        if (option == 1) readEquation();
        else if (option == 2) printAll();
        else if (option == 3) deleteEquation();
        else if (option == 0){
            printf("quit");
            quit = true;
            continue;
        }
    }
    return 0;
}