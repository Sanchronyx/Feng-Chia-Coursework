#include <stdio.h>

int main(void){
    int money = 0, track[3], temp = 0, i = 0;
    scanf("%d", &money);
    if (money > 1000 || money < 100){
        printf("ERROR");
    }
    else {
        for (i = 0; i < 3; i++){
        track[i] = money % 10;
        money /= 10;
        }
        for (i = 2; i >= 0; i--){
            printf("%d\n", track[i]);
        }
    }
    
}