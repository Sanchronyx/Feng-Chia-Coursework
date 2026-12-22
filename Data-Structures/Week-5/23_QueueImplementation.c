#include <stdio.h>
#include <string.h>
#include <stdbool.h>

#define MAX 1000

int size = 0, num = 0, front = 0, tail = 0;
char queue[MAX];

void enqueue(){
    char element;
    scanf(" %c", &element);
    size = tail - front + 1;
    if (size > num){
        printf("Queue full\n");
        return;
    }
    queue[tail++] = element;
    printf("OK\n");
}

void dequeue(){
    size = tail - front + 1;
    if (size <= 0 || queue[front] == '\0'){
        printf("Queue empty\n");
        return;
    }
    else printf("%c\n", queue[front++]);
}

int main(void){
    memset(queue, '\0', sizeof(queue));
    int option = 0;
    bool quit = false;
    while (!quit){
        scanf("%d", &option);
        if (option == 1){
            scanf("%d", &num);
            printf("OK\n");
        }
        else if (option == 2)enqueue();
        else if (option == 3)dequeue();
        else if (option == 0){
            printf("quit");
            quit = true;
        }
    }
    return 0;
}