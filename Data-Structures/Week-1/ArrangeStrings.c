#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>

#define MAX 5

void compareString(char str[MAX][20]) {
  int i, j;
  for (i = 0; i < MAX - 1; i++) {
    int min = i;
    for (j = i + 1; j < MAX; j++) {
      if (strcmp(str[j], str[min]) > 0) min = j;
    }
    if (min != i) {
      char temp[20];
      strcpy(temp, str[i]);
      strcpy(str[i], str[min]);
      strcpy(str[min], temp);
    }
  }
    for (i = 0; i < MAX; i++){
        printf("%s\n", str[i]);
    }
}

void yearConv(int year, int month, int date) {
  int cy = 0;
  if (year < 1911) {
    printf("ERROR");
    return;
  }
  if (month < 1 || month > 12) {
    printf("ERROR");
    return;
  }
  if (date < 1 || date > 31) {
    printf("ERROR");
    return;
  }
  if (month == 2 && date > 28) {
    if ((year % 4 == 0 && year % 100 != 0) || year % 400 == 0) {
      if (date > 29) {
        printf("ERROR");
        return;
      }
    } else {
      printf("ERROR");
      return;
    }
  }
  cy = year - 1911;
  printf("%d/%02d/%02d", cy, month, date);
}


int main(void){

    char string[MAX][20], date[MAX];
    int i = 0, year = 0, month = 0, day = 0;

    for (i = 0; i < MAX; i++){
        scanf("%s", string[i]);
    }

    compareString(string);
    scanf("%s", date);

    int len = strlen(date), count = 0;

    for (i = 0; i < len; i++){
        if (date[i] == '/')count++;
        if (count >= 3){
            printf("ERROR");
            return 0;
        }
    }
    if (count == 2){
        sscanf(date, "%d/%d/%d", &year, &month, &day);
        yearConv(year, month, day);
    }
    else printf("ERROR");
    return 0;
}