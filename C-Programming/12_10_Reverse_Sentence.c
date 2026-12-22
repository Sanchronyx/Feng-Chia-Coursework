#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX 1000

int top = -1;
char **stack;

int isEmpty(){
    return top == -1;
}

void push(char *string){
    stack[++top] = string;
}

char* pop(){
    if (isEmpty()) return NULL;
    else return stack[top--];
}

void reverse(char *string){
    char *token = " \n", *ptr;
    ptr = strtok(string, token);
    while (ptr != NULL){
        push(ptr);
        ptr = strtok(NULL, token);
    }
    
    while (!isEmpty()){
        printf("%s ", pop());
    }
}

int main(void){
    int i = 0;
    char *string = (char*)malloc(MAX * sizeof(char));
    stack = (char**)malloc(MAX * sizeof(char));
    printf("Enter a sentence: ");
    fgets(string, MAX, stdin);
    string[strcspn(string, "\n")] = '\0';
    printf("Reversed sentence: ");
    reverse (string);
    free (stack), free(string);
    return 0;
}