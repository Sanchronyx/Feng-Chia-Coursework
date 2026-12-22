#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdlib.h>

#define MAX 100

char string[MAX];

typedef struct functionFormat {
    char negpos;
    int coeff;
    int exp;
    char be;
} func;

void eread(){
    func calc[MAX];
    bool flag = false;
    memset(calc, 0, sizeof(calc));
    memset(string, '\0', sizeof(string));
    scanf("%s", string);
    int i = 0, len = strlen(string), index = 0;
    
    for (i = 0; i < len; i++){
        if (string[i-1] == '=' && (isdigit(string[i]))){
            calc[index++].negpos = '+';
        }
        else if (string[i] == '-' || string[i] == '+') {
            calc[index++].negpos = string[i];
        }
    }

    index = 0;
    char *ptr, token[] = {"-\\+"}, split[MAX];
    if (sscanf(string,"%c=%s", &calc[index].be, split) != 2){
        printf("ERROR\n");
        return;
    }
    ptr = strtok(split, token);
    while (ptr != NULL){
        if (strchr(ptr, 'x')){
            if (strchr(ptr, '^')){
                if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+')sscanf(ptr,"%dx^%d", &calc[index].coeff, &calc[index].exp);
                else {
                    calc[index].coeff = 1;
                    sscanf(ptr, "x^%d", &calc[index].exp);
                }
            }
            else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
                sscanf(ptr, "%dx", &calc[index].coeff);
                calc[index].exp = 1;
            }
        }
        else if (isdigit(ptr[0]) || ptr[0] == '-' || ptr[0] == '+'){
            sscanf(ptr, "%d", &calc[index].coeff);
            calc[index].exp = 0;
        }
        index++;
        ptr = strtok(NULL, token);
    }
    for (i = 0; i < index; i++){
        if (calc[i].exp < calc[i+1].exp){
            flag = true;
            break;
        }
    }
    if (flag){
        printf("ERROR\n");
        return;
    }
    else if (!flag) {
        i = 0;
        printf("%c\n", calc[i].be);
        for (i = 0; i < index; i++){
            if (calc[i].negpos == '-')printf("-");
            printf("%d %d", calc[i].coeff, calc[i].exp);
            if (i < index-1)printf("\n");
        }
        printf("\n");
    }
}

int main(void){

    int option = 1;
    bool quit = false;
    while (!quit){
        scanf("%d", &option);
        getchar();
        if (option == 1){
            eread();
        }
        else if (option == 2)printf("Not yet\n");
        else if (option == 3)printf("Not yet\n");
        else if (option == 5)printf("Not yet\n");
        else if (option == 0){
            printf("quit\n");
            quit = true;
            continue;
        }
    }
    return 0;
}