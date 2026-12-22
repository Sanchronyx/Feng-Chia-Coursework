#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <ctype.h>

#define MAX 20
#define DATE "%d/%02d/%02d"

typedef struct Record{
    char Name[MAX];
    char Event[MAX];
    int year, month, day;
    char Location[MAX];
    int Position;
} rec;

void EnterRecord(rec *AppBook, int *count){
    bool exist = false;
    int i = 0, j = 0;
    int year = 0, month = 0, day = 0;
    if (*count > 10){
        printf("Full\n");
        return;
    }
    else {
        printf("Input\n");
        scanf("%s", AppBook[(*count)].Name);
        scanf("%s", AppBook[(*count)].Event);
        scanf(DATE, &AppBook[(*count)].year, &AppBook[(*count)].month, &AppBook[(*count)].day);
        scanf("%s", AppBook[(*count)].Location);
    }
    for (i = 0; i < *count; i++){
        if (*count != i){
            if(
                strcmp(AppBook[*count].Name, AppBook[i].Name) == 0 && 
                strcmp(AppBook[*count].Event, AppBook[i].Event) == 0 && 
                (AppBook[*count].year == AppBook[i].year) && 
                (AppBook[*count].month == AppBook[i].month) && 
                (AppBook[*count].day == AppBook[i].day) && 
                strcmp(AppBook[*count].Location, AppBook[i].Location) == 0)
            {
            exist = true;
            break;
            }
        }
        else continue;
    }

    if (exist){
        printf("Existed\n");
        return;
    }

    else {
        AppBook[(*count)].Position = *count;
        printf("%d %s %s " DATE " %s\n", AppBook[(*count)].Position, AppBook[(*count)].Name, AppBook[(*count)].Event, 
        AppBook[(*count)].year, AppBook[(*count)].month, AppBook[(*count)].day, AppBook[(*count)].Location);
        (*count)++;
        AppBook[(*count)].Position++;
    }
}

int main(void){
    bool quit = false;
    int choice = 0; 
    rec AppBook[MAX]; 
    int count = 1;
    AppBook[0].Position = 1;

    while (!quit){
        scanf("%d", &choice);
        if (choice == 1){
            EnterRecord(AppBook, &count);
        }
        else if (choice == 2)printf("Not yet\n");
        else if (choice == 3)printf("Not yet\n");
        else if (choice == 4)printf("Not yet\n");
        else if (choice == 5)printf("Not yet\n");
        else if (choice == 9){
            printf("Quit\n");
            quit = true;
            return 0;
        }
        else printf("ERROR\n");
    }
    return 0;
}