#include <stdio.h>
#define MAX 5

int main(void){
    float n1 = 0, n2 = 0, n3 = 0, n4 = 0, n5 = 0, avg = 0;
    int sum = 0, i = 0, j = 0, sn = 0;
    while (i < 2){
        scanf("%f %f %f %f %f", &n1, &n2, &n3, &n4, &n5);
        avg = (n1 + n2+ n3 + n4 + n5) / 5;
        scanf("%d", &sn);
        for (j = 1; j <= sn; j++){
        sum += j;
        }
        printf("%.2f\n%d\n", avg, sum);
        avg = 0, sum = 0;
        i++;
    }
    return 0;
    }
