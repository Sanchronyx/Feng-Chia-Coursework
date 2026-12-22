#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <ctype.h>

#define MAX 100
#define DATE "%d/%02d/%02d"

int totalCount = 0;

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
    if (*count >= 10){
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
                strcmp(AppBook[*count].Location, AppBook[i].Location) == 0){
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
        AppBook[(*count)].Position = ++totalCount;
        printf("%d %s %s " DATE " %s\n", AppBook[(*count)].Position, AppBook[(*count)].Name, AppBook[(*count)].Event, 
        AppBook[(*count)].year, AppBook[(*count)].month, AppBook[(*count)].day, AppBook[(*count)].Location);
        (*count)++;
        AppBook[(*count)].Position++;
    }
}

void DeleteRecord(rec *AppBook, int *count){
    int i = 0, j = 0, toDelete = 0, index = 0;
    bool exist = false;
    rec temp[MAX];
    if (*count == 0)printf("No Data\n");
    else {
        printf("Delete: ");
        for (i = 0; i < *count; i++){
            printf("%d", AppBook[i].Position);
            if (i != *count-1)printf(" ");
        }
        printf("\n");
        while (!exist){
            scanf("%d", &toDelete);
            for (i = 0; i < *count; i++){
                if (toDelete == AppBook[i].Position)exist = true;
            }
            if (!exist){
                printf("No Data\n");
                continue;
            }
            if (exist){
                for (i = 0; i < *count; i++){
                    if (toDelete == AppBook[i].Position) continue;
                    else temp[index++] = AppBook[i];
                }
                for (i = 0; i < index; i++){
                    AppBook[i] = temp[i];
                }
                for (i = 0; i < *count-1; i++){
                    for (j = 0; j < *count - i - 1; j++){
                        if (AppBook[j].Position > AppBook[j+1].Position){
                            temp[j] = AppBook[j];
                            AppBook[j] = AppBook[j+1];
                            AppBook[j+1] = temp[j]; 
                        }
                    }
                }
                printf("Series: ");
                for (i = 0; i < index; i++){
                    printf("%d", AppBook[i].Position);
                    if (i < index-1)printf(" ");
                }
                printf("\n");
                (*count) = index;
                return;
            }
        }
    }
}

int main(void){
    bool quit = false;
    int choice = 0; 
    rec AppBook[MAX]; 
    int count = 0;

    while (!quit){
        scanf("%d", &choice);
        if (choice == 1) EnterRecord(AppBook, &count);
        else if (choice == 2)DeleteRecord(AppBook, &count);
        else if (choice == 3)printf("Not yet\n");
        else if (choice == 4)printf("Not yet\n");
        else if (choice == 9){
            printf("Quit\n");
            quit = true;
        }
        else printf("ERROR\n");
    }
    return 0;
}