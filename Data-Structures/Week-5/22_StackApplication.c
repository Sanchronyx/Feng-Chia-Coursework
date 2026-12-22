#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdbool.h>

#define MAX 100

char stack[MAX];
int count = -1;

void push(char acc){
    stack[++count] = acc;
}
char pop(){
    return stack[count--];
}

int main(void){

    bool quit = false;
    char input[MAX];
    int i = 0, tally = 0, check = 0;
    while (!quit){
        count = -1, tally = 0, check = 1;
        fgets(input, sizeof(input), stdin);
        int len = strlen(input);
        if (input[len-1] == '\n')input[len-1] = '\0';
        if (strcmp(input, "0") == 0)check = 0;
        if (check == 0){
            printf("quit\n");
            quit = true;
            continue;
        }
        for (i = 0; i < len; i++){
            if (input[i] == '[' || input[i] == '(' || input[i] == '{'){
                push(input[i]);
            }
            else if (input[i] == ']' || input[i] == ')' || input[i] == '}'){
                if (count < 0){
                    tally = -1;
                    break;
                }
                char popped = pop();
                if (input[i] == ']' && popped != '[' || (input[i] == '}' && popped != '{') ||(input[i] == ')' && popped != '(')){
                        tally = -1;
                        break;
                    }
            }
        }
        if (tally == 0 && count == -1)printf("True\n");
        else printf("False\n");
    }   
    return 0;
}