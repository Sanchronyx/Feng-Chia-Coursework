#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <ctype.h>
#include <time.h>
#include <stdlib.h>

#define MAX 100
#define DATE "%d/%02d/%02d"

int totalCount = 0;

typedef struct Record{
    char Name[MAX];
    char Event[MAX];
    int year, month, day;
    char Location[MAX];
    int Position;
    time_t Timestamp;
    char sortMode[MAX];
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
        AppBook[(*count)].Timestamp = time(NULL);
    }
}

void DeleteRecord(rec *AppBook, int *count){
    int i = 0, j = 0, toDelete = 0, index = 0;
    bool exist = false;
    rec temp[MAX];
    if (*count == 0)printf("No Data\n");
    else {
        for (i = 0; i < *count-1; i++){
                    for (j = 0; j < *count - i - 1; j++){
                        if (AppBook[j].Position > AppBook[j+1].Position){
                            temp[j] = AppBook[j];
                            AppBook[j] = AppBook[j+1];
                            AppBook[j+1] = temp[j]; 
                        }
                    }
                }                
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

void SortRecord(rec *AppBook, int count){
    rec temp;
    char option;
    int i = 0, j = 0;
    if (count == 0){
        printf("No Data\n");
        return;
    }
    scanf(" %c", &option);
    printf("Sorting\n");
    if (option == 'A'){
        for (i = 0; i < count - 1; i++){
            for (j = 0; j < count - i - 1; j++){
                if (AppBook[j].Position > AppBook[j+1].Position){
                    temp = AppBook[j];
                    AppBook[j] = AppBook[j+1];
                    AppBook[j+1] = temp;
                }
            }
        }
        for (i = 0; i < count; i++){
            printf("%d %s %s " DATE " %s\n", AppBook[(i)].Position, AppBook[(i)].Name, AppBook[(i)].Event, 
            AppBook[(i)].year, AppBook[(i)].month, AppBook[(i)].day, AppBook[(i)].Location);
        }
        return;
    }
    else if (option == 'B'){
        for (i = 0; i < count - 1; i++){
            for (j = 0; j < count - i - 1; j++){
                if (AppBook[j].year > AppBook[j + 1].year ||
                    (AppBook[j].year == AppBook[j + 1].year && AppBook[j].month > AppBook[j + 1].month) ||
                    (AppBook[j].year == AppBook[j + 1].year && AppBook[j].month == AppBook[j + 1].month && AppBook[j].day > AppBook[j + 1].day) ||
                    (AppBook[j].year == AppBook[j + 1].year && AppBook[j].month == AppBook[j + 1].month && AppBook[j].day == AppBook[j + 1].day &&
                    AppBook[j].Timestamp > AppBook[j + 1].Timestamp)) {
                    
                    temp = AppBook[j];
                    AppBook[j] = AppBook[j + 1];
                    AppBook[j + 1] = temp;
                }
            }
        }
        for (i = 0; i < count; i++){
            printf("%d %s %s " DATE " %s\n", AppBook[(i)].Position, AppBook[(i)].Name, AppBook[(i)].Event, 
            AppBook[(i)].year, AppBook[(i)].month, AppBook[(i)].day, AppBook[(i)].Location);
        }
        return;
    }
}

void SearchRecord(rec *AppBook, int count){
    rec foundArray[MAX];
    int index = 0, i = 0;
    char searchTerm[MAX];
    int year = 0, month = 0, day = 0;
    bool found = false;
    if (count == 0){
        printf("No Data\n");
        return;
    }
    else {
        scanf("%s", searchTerm);
        printf("Searching\n");
        sscanf(searchTerm, DATE, &year, &month, &day);
        for (i = 0; i < count; i++){
            if (strstr(AppBook[i].Name, searchTerm) != NULL ||
                strstr(AppBook[i].Event, searchTerm) != NULL ||
                AppBook[i].year == year && AppBook[i].month == month && AppBook[i].day == day||
                strstr(AppBook[i].Location, searchTerm) != NULL){
                foundArray[index++] = AppBook[i];
                found = true;
            }
        }
        if (!found){
            printf("No Data\n"); 
            return;
        }
        else {
            for (i = 0; i < index; i++){
            printf("%d %s %s " DATE " %s\n", foundArray[(i)].Position, foundArray[(i)].Name, foundArray[(i)].Event, 
            foundArray[(i)].year, foundArray[(i)].month, foundArray[(i)].day, foundArray[(i)].Location);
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
        else if (choice == 2) DeleteRecord(AppBook, &count);
        else if (choice == 3) SortRecord(AppBook, count);
        else if (choice == 4) SearchRecord(AppBook, count);
        else if (choice == 9){
            printf("Quit\n");
            quit = true;
        }
        else printf("ERROR\n");
    }
    return 0;
}