#include <stdio.h>
#include <string.h>
#include <stdbool.h>
#include <stdlib.h>
#include <ctype.h>
#include <time.h>

#define MAX 100
#define ALPHA 26

typedef struct function{
    char negpos;
    char front[ALPHA];
    int nExp;
    int coeff;
    int exp;
    char var;
}func;


void readEquation(){
    func calc[MAX];
    char string[MAX], *ptr, token[] = {"+\\-"}, fh, sh[MAX];
    int index = 0, i = 0, j = 0;
    memset(string, '\0', sizeof(string));
    scanf("%s", string);

    sscanf(string, "%c=%s", &fh, sh);
    int storLet = fh - 'A';
    calc[index].front[storLet] = fh;

    int len = strlen(string);
    for (i = 1; i < len; i++){
        if (string[i-1] == '=' && (isdigit(string[i]))){
            calc[index++].negpos = '+';
        }
        else if (string[i] == '-' || string[i] == '+') {
            calc[index++].negpos = string[i];
        }
    }
    index = 0;
    ptr = strtok(sh, token);
    while (ptr != NULL){
        if (strchr(ptr, 'x') || strchr(ptr, 'y')){
            if (strchr(ptr, '^')){
                if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+')sscanf(ptr,"%d%c^%d", &calc[index].coeff, &calc[index].var, &calc[index].exp);
                else {
                    calc[index].coeff = 1;
                    sscanf(ptr, "%c^%d", &calc[index].var, &calc[index].exp);
                }
            }
            else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
                sscanf(ptr, "%d%c", &calc[index].coeff, &calc[index].var);
                calc[index].exp = 1;
            }
            else if (isalpha(ptr[0])){
                sscanf(ptr, "%c", &calc[index].var);
                calc[index].exp = 1;
                calc[index].coeff = 1;
            }
        }
        else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
            sscanf(ptr, "%d", &calc[index].coeff);
            calc[index].exp = 0;
            calc[index].var = '\0';
        }
        index++;
        ptr = strtok(NULL, token);
    }
    i = 0;
    calc[i].nExp = index;
    printf("%c %d\n", fh, calc[i].nExp);
    for (i = 0; i < index; i++){
        if (calc[i].negpos == '-')printf("-");
        printf("%d %d", calc[i].coeff, calc[i].exp);
        if (calc[i].var != '\0') printf(" %c", calc[i].var);
        else continue;
        if (i < index-1)printf("\n");
    }
    printf("\n");
    calc[i].front[fh - 'A'] = fh;
}

int main(void){
    int option = 0;
    bool quit = false;
    while (!quit){
        scanf("%d", &option);
        getchar();
        if (option == 1) readEquation();
        else if (option == 0){
            printf("quit");
            quit = true;
            continue;
        }
    }
    return 0;
}