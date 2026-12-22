#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdlib.h>
#include <time.h>

#define MAX 100
#define ALPHA 26

char string[MAX];

typedef struct {
    char equation[MAX];
    time_t timestamp;
} Equation;

Equation equations[ALPHA];

typedef struct {
    int coeff;
    int exp;
} Term;

void eread() {
    Term terms[MAX];
    int index = 0, i = 0;

    // Initialize terms array
    for (int j = 0; j < MAX; j++) {
        terms[j].coeff = 0;
        terms[j].exp = 0;
    }

    // Read input equation
    scanf("%s", string);

    // Extract variable and terms
    char variable = string[0];
    strcpy(equations[variable - 'A'].equation, string);
    equations[variable - 'A'].timestamp = time(NULL);

    // Find the '=' sign and move past it
    for (i = 1; string[i] != '\0'; i++) {
        if (string[i] == '=') {
            break;
        }
    }
    i++; // Move past '='

    // Parse terms
    while (string[i] != '\0') {
        // Check for sign
        int sign = 1;
        if (string[i] == '+' || string[i] == '-') {
            if (string[i] == '-') {
                sign = -1;
            }
            i++;
        }

        // Check for coefficient
        int coeff = 0;
        if (isdigit(string[i])) {
            coeff = atoi(&string[i]);
            while (isdigit(string[i])) {
                i++;
            }
        } else if (string[i] == 'x' || string[i] == '\0') {
            coeff = 1;
        }
        coeff *= sign;

        // Check for exponent
        int exp = 0;
        if (string[i] == 'x') {
            if (string[i + 1] == '^') {
                exp = atoi(&string[i + 2]);
                while (isdigit(string[i + 2])) {
                    i++;
                }
                i += 2; // Move past '^' and exponent digits
            } else {
                exp = 1;
                i++;
            }
        }

        // Add the term to the list, combining if necessary
        bool combined = false;
        for (int j = 0; j < index; j++) {
            if (terms[j].exp == exp) {
                terms[j].coeff += coeff;
                combined = true;
                break;
            }
        }
        if (!combined) {
            terms[index].coeff = coeff;
            terms[index].exp = exp;
            index++;
        }

        if (string[i] == '+' || string[i] == '-') {
            continue;
        } else {
            i++; // Move to next character
        }
    }

    // Sort the terms by exponent in descending order
    for (int k = 0; k < index - 1; k++) {
        for (int l = k + 1; l < index; l++) {
            if (terms[k].exp < terms[l].exp) {
                Term temp = terms[k];
                terms[k] = terms[l];
                terms[l] = temp;
            }
        }
    }

    // Print parsed equation
    printf("%c\n", variable);
    for (i = 0; i < index; i++) {
        if (terms[i].coeff != 0) {
            printf("%d %d\n", terms[i].coeff, terms[i].exp);
        }
    }
}

void printEquation() {
    char variable;
    scanf(" %c", &variable);
    if (isalpha(variable)) {
        if (equations[variable - 'A'].equation[0] != '\0') {
            printf("%s\n", equations[variable - 'A'].equation);
        } else {
            printf("NO EQUATION\n");
        }
    } else {
        printf("ERROR\n");
    }
}

void printAll() {
    int i;
    bool found = false;
    for (i = 0; i < ALPHA; i++) {
        if (equations[i].equation[0] != '\0') {
            printf("%s\n", equations[i].equation);
            found = true;
        }
    }
    if (!found) {
        printf("NO EQUATION\n");
    }
}

int main(void) {
    int option = 1;
    bool quit = false;
    while (!quit) {
        scanf("%d", &option);
        getchar();
        switch (option) {
            case 1:
                eread();
                break;
            case 2:
                printEquation();
                break;
            case 3:
                printAll();
                break;
            case 0:
                printf("quit\n");
                quit = true;
                break;
            default:
                printf("Invalid option\n");
                break;
        }
    }
    return 0;
}
