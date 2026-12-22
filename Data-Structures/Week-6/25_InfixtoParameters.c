#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdlib.h>

#define MAX 100
#define ALPHA 26

int main(void){
    char poly[MAX];
    int letters[MAX], coeff[MAX];
    int i = 0, index = 0, value = 0, count = 0;
    bool seen[ALPHA] = {false};
    while (1){
        memset(seen, false, sizeof(seen));
        index = 0, count = 0;
        fgets(poly, sizeof(poly), stdin);
        int len = strlen(poly);
        if (poly[len] == '\n')poly[len] = '\0'; 
        if (poly[0] == '0'){
            printf("quit");
            break;
        }
        else {
            for (i = 0; i < len; i++){
                if (isalpha(poly[i])){
                    value = poly[i] - 'a';
                    if (seen[value] == false) {
                        seen[value] = true;
                        letters[count++] = poly[i];
                    }
                    else continue;
                }
            }
            for (i = 0; i < count; i++){
                scanf("%d", &coeff[i]);
            }
            printf("%s", poly);
            for (i = 0; i < count; i++){
                printf("%c=%d\n", letters[i], coeff[i]);
            }
        }
        // getchar();
    }
    return 0;
}
