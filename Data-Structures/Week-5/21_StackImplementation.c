#include <stdio.h>
#include <stdbool.h>
#include <stdlib.h>

#define MAX 10

int count = -1, num = 0;

void pop(char *stack);
void push(char *stack);

int main(void){
    int option = 0;
    char stack[MAX];
    bool quit = false;
    while (!quit){
        scanf("%d", &option);
        if (option == 1){
            scanf("%d", &num);
            count = -1;
            printf("OK\n");
        }
        else if (option == 2)push(stack);
        else if (option == 3)pop(stack);
        else if (option == 0){
            quit = true;
            printf("quit");
        }
    }
    return 0;
}

void push(char *stack){
    char element;
    scanf(" %c", &element);
    if (count == num-1){
        printf("Stack full\n");
        return;
    }
    stack[++count] = element;
    printf("OK\n");
}

void pop(char *stack){
    int i = 0;
    if (count == -1)printf("Stack empty\n");
    else printf("%c\n", stack[count--]);
}