#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <stdlib.h>

#define MAX 100
#define ALPHA 26

bool symbolCheck(char ch) {
    return (ch == '+' || ch == '-' || ch == '*' || ch == '/' || ch == '%' || ch == '^');
}

int precedence(char ch) {
    if (ch == '+' || ch == '-') return 1;
    else if (ch == '*' || ch == '/' || ch == '%') return 2;
    else if (ch == '^') return 3;
    else return -1; 
}

double calculation(){

}

void infixToPostfix(){
    
}

int main(void){

    char string[MAX], alpha[ALPHA];
    bool detect[ALPHA];
    int num[MAX], i = 0, stor[MAX];
    while (1){
        memset(detect, false, sizeof(detect));
        fgets(string, sizeof(string), stdin);
        int len = strlen(string), count = 0, check = 0;
        if (string[len] == '\n')string[len] = '\0';
        if (strcmp(string, "0")){
            printf("quit");
            break;
        }
        else {
            for (i = 0; i < len; i++){
                if (isalpha(string[i])){
                    check = string[i] - 'a';
                    if (detect[check] == false){
                        detect[check] = true;
                        stor[count] = check;
                        alpha[count++] = string[i];
                    }
                }
            }
            for (i = 0; i < count; i++){
                scanf("%d", &num[i]);
            }
            int counter = 0;
            for (i = 0; i < len; i++){
                if (isalpha(string[i])){
                    if (detect[stor[counter]] == true){
                        string[i] = stor[counter++];
                    }
                }
            }
        }
    }
    return 0;
}