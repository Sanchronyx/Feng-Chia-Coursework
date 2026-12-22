#include <stdio.h>

#define MAX 5

int isPalindrome(int num) {
    int digits[MAX];
    
    for (int i = 0; i < MAX; i++) {
        digits[i] = num % 10;
        num /= 10;
    }

    for (int i = 0, j = MAX - 1; i < MAX; i++, j--) {
        if (digits[i] != digits[j]) {
            return 0;
        }
    }
    
    return 1;
}

int main(void) {
    int input;
    
    while (1) {
        scanf("%d", &input);

        if (input == 0) {
            printf("quit\n");
            break;
        } else if (input > 99999 || input < 10000) {
            printf("ERROR\n");
        } else if (isPalindrome(input) == 1) {
            printf("YES\n");
        } else {
            printf("NO\n");
        }
    }

    return 0;
}
