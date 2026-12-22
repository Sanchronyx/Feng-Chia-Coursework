#include <stdio.h>
#include <stdlib.h>

#define MAX 50

int letterConverter(char grade){
    if (grade == 'A') return 4;
    else if (grade == 'B') return 3;
    else if (grade == 'C') return 2;
    else if (grade == 'D') return 1;
    else if (grade == 'F') return 0;
    else return -1;
}

int main(void){
    const char grades[] = {'A', 'B', 'C', 'D'};
    char input;
    int sum = 0, avgCounter = 0, avg = 0;
    printf("Enter your grades: ");
    while  (scanf(" %c", &input) != EOF){
        sum += letterConverter(input);
        avgCounter++;
    }
    avg = sum / avgCounter;
    printf("Your GPA is: %d", avg);
    return 0;
}