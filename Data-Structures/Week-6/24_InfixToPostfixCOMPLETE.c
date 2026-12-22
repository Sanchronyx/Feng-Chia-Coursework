#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <ctype.h>

#define MAX 100

int count = -1;
char stack[MAX];

char pop() {
    return stack[count--];
}

void push(char element) {
    stack[++count] = element;
}

bool symbolCheck(char ch) {
    return (ch == '+' || ch == '-' || ch == '*' || ch == '/' || ch == '%' || ch == '^');
}

int precedence(char ch) {
    if (ch == '+' || ch == '-') return 1;
    else if (ch == '*' || ch == '/' || ch == '%') return 2;
    else if (ch == '^') return 3;
    else
        return -1; 
}

void inToPostFix(char *input, char *postFix) {
    int len = strlen(input);
    int index = 0;
    for (int i = 0; i < len; i++) {
        char ch = input[i];
        if (symbolCheck(ch)) {
            while (count != -1 && precedence(stack[count]) >= precedence(ch)) {
                postFix[index++] = pop();
            }
            push(ch);
        } else if (ch == '(') {
            push(ch);
        } else if (ch == ')') {
            while (count != -1 && stack[count] != '(') {
                postFix[index++] = pop();
            }
            if (count == -1) {
                strcpy(postFix, "ERROR");
                return;
            }
            pop(); 
        } else {
            postFix[index++] = ch;
        }
    }
    while (count != -1) {
        if (stack[count] == '(') {
            strcpy(postFix, "ERROR");
            return;
        }
        postFix[index++] = pop();
    }
    postFix[index] = '\0';
}

int main() {
    char input[MAX];
    char postFix[MAX];
    while (1) {
        scanf(" %s", input);
        if (strcmp(input, "0") == 0) {
            printf("quit\n");
            return 0;
        }
        inToPostFix(input, postFix);
        if (strcmp(postFix, "ERROR") == 0) {
            printf("ERROR\n");
        } else {
            printf("Postfix expression:%s\n", postFix);
        }
    }
    return 0;
}
