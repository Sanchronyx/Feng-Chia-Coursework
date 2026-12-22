#include <stdio.h>
#include <stdbool.h>

#define MAX 20
#define DATE "%d/%d/%d"

void EnterRecord(char *string, int *num){
    int year = 0, month = 0, day = 0;
    scanf("%s", &string[(*num)++]);
    scanf("%s", &string[(*num)++]);
    scanf(DATE, &year, &month, &day);
    scanf("%s", &string[(*num)++]);
    printf("OK\n");
}

int main(void){
    bool quit = false;
    int choice = 0; 
    char AppBook[MAX]; 
    int count = 0;
    while (!quit){
        scanf("%d", &choice);
        if (choice == 1){
            printf("Input\n");
            EnterRecord(AppBook, &count);
        }
        else if (choice == 2)printf("Display\n");
        else if (choice == 3)printf("Sorting\n");
        else if (choice == 4)printf("Delete\n");
        else if (choice == 5)printf("Search\n");
        else if (choice == 6){
            printf("Quit\n");
            break;
        }
        else printf("ERROR\n");
    }
    return 0;
}