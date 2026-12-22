#include <stdio.h>
#include <string.h>

#define MAX 5
#define DATE_FORMAT "%d/%d/%d"

void compStr(char strings[MAX][20]) {
    for (int i = 0; i < MAX - 1; i++) {
        for (int j = 0; j < MAX - i - 1; j++) {
            if (strlen(strings[j]) < strlen(strings[j + 1])) {
                char temp[20];
                strcpy(temp, strings[j]);
                strcpy(strings[j], strings[j + 1]);
                strcpy(strings[j + 1], temp);
            }
        }
    }

    for (int i = 0; i < MAX; i++) {
        printf("%s\n", strings[i]);
    }
}

void chineseDate(int year, int month, int day) {
    if (year >= 1911) {
        int minguoYear = year - 1911;
        printf("%02d/%02d/%02d\n", minguoYear, month, day);
    } else {
        printf("ERROR\n");
    }
}

int main() {
    char strings[MAX][20];
    int year, month, day;

    for (int i = 0; i < MAX; i++) {
        scanf("%s", strings[i]);
    }

    compStr(strings);

    scanf(DATE_FORMAT, &year, &month, &day);
    chineseDate(year, month, day);

    return 0;
}
