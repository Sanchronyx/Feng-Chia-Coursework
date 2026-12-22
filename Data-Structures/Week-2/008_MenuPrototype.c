#include <stdio.h>
#include <stdbool.h>
#include <time.h>

#define MAX 100
#define DATE "%d/%02d/%02d"

struct Record {
    char firstName[MAX];
    char Event[MAX];
    char Job [MAX];
    int year, month, day;
    time_t timestamp;
};

void EnterRecord(struct Record *AppBook, int *count){
    scanf("%s", &AppBook[*count].firstName);
    scanf("%s", &AppBook[*count].Event);
    scanf(DATE, &(AppBook[*count].year), &(AppBook[*count].month), &(AppBook[*count].day));
    scanf("%s", &AppBook[*count].Job);
    printf("OK\n");
    AppBook[*count].timestamp = time(NULL);
    (*count)++;
}

void DisplayRecord(struct Record *AppBook, int count){
    int i = 0;
    if (AppBook->firstName[0] == '\0')printf("No Data\n"); 
    else for (i = 0; i < count; i++){
        printf("%s %s " DATE " %s\n", AppBook[i].firstName, AppBook[i].Event, AppBook[i].year, AppBook[i].month, AppBook[i].day, AppBook[i].Job);
    }
}

void SortRecord(struct Record *AppBook, int count){
    int i, j;
    for (i = 0; i < count - 1; i++){
        for (j = 0; j < count - i - 1; j++){
            if (AppBook[j].year > AppBook[j + 1].year ||
                (AppBook[j].year == AppBook[j + 1].year && AppBook[j].month > AppBook[j + 1].month) ||
                (AppBook[j].year == AppBook[j + 1].year && AppBook[j].month == AppBook[j + 1].month && AppBook[j].day > AppBook[j + 1].day) ||
                (AppBook[j].year == AppBook[j + 1].year && AppBook[j].month == AppBook[j + 1].month && AppBook[j].day == AppBook[j + 1].day &&
                AppBook[j].timestamp > AppBook[j + 1].timestamp)) {
                
                struct Record temp = AppBook[j];
                AppBook[j] = AppBook[j + 1];
                AppBook[j + 1] = temp;
            }
        }
    }
    for (i = 0; i < count; i++){
        printf("%s %s " DATE " %s\n", AppBook[i].firstName, AppBook[i].Event, AppBook[i].year, AppBook[i].month, AppBook[i].day, AppBook[i].Job);
    }
}


int main(void){
    bool quit = false;
    int choice = 0; 
    struct Record AppBook[MAX] = {0};
    for (int i = 0; i < 1; i++){
        AppBook[i].firstName[0] = '\0';
        AppBook[i].Event[0] = '\0'; 
    }
    int count = 0;
    while (!quit){
        scanf("%d", &choice);
        if (choice == 1){
            printf("Input\n");
            EnterRecord(AppBook, &count);
        }
        else if (choice == 2){
            printf("Display\n");
            DisplayRecord(AppBook, count);
        }
        else if (choice == 3){
            printf("Sorting\n");
            SortRecord(AppBook, count);
        }
        else if (choice == 4)printf("Delete\n");
        else if (choice == 5)printf("Search\n");
        else if (choice == 6){
            printf("Quit\n");
            quit = true;
        }
        else printf("ERROR\n");
    }
    return 0;
}