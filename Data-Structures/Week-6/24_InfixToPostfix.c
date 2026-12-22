#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>

#define MAX 100

int count = -1;
char stack[MAX];

char pop(){
    return stack[count--];
}

void push(char *element){
    stack[++count] = element;
}

bool symbolCheck(char ch){
    if (ch == '+' || ch == '-' || ch == '*' || ch == '/' || ch == '%' || ch == '^') return true;
    else return false;
}

int precedence(char ch){
    if (ch == '+' || ch == '-')return 1;
    else if (ch == '*' || ch == '/' || ch == '%')return 2;
    else if (ch == '^')return 3;
}

void inToPostFix(char *stack, char *postFix){
    char output[MAX];
    int i = 0, len = strlen(postFix), index = 0;
    char popped;
    printf("Postfix expression: ");
    for (i = 0; i < len; i++){
        if (!symbolCheck)output[index] = postFix[i];
        else if (postFix[i] == '('){
            push(postFix[i]);
            if (symbolCheck)push(postFix[i]);
        }
    }
    printf("\n");
}

int main(void){
    int i = 0, len = 0;
    char postFix[MAX];
    while(1){
        fgets(postFix, sizeof(postFix), stdin);
        len = strlen(postFix);
        postFix[len] = '\0';
        if (strcmp(postFix, "0") == 0){
            printf("quit");
            break;
        }
        inToPostFix(stack, postFix);
    }
    return 0;
}