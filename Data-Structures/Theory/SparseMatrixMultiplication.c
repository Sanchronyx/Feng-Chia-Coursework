#include <stdio.h>
#include <stdlib.h> // For exit()

#define MAX_COL 100 // Define your maximum number of columns here
#define MAX_TERMS 100 // Define your maximum number of terms here

typedef struct {
    int row;
    int col;
    int value;
} term;

#define COMPARE(a, b) (((a) < (b)) ? -1 : ((a) == (b)) ? 0 : 1)

void fastTranspose(term a[], term b[]) {
    int row_terms[MAX_COL], starting_pos[MAX_COL];
    int i, j, num_cols = a[0].col, num_terms = a[0].value;

    b[0].row = num_cols;
    b[0].col = a[0].row;
    b[0].value = num_terms;

    if (num_terms > 0) { // Nonzero matrix
        for (i = 0; i < num_cols; i++)
            row_terms[i] = 0;
        for (i = 1; i <= num_terms; i++){
            row_terms[a[i].col]++;
        }
        starting_pos[0] = 1;
        for (i = 1; i < num_cols; i++)
            starting_pos[i] = starting_pos[i - 1] + row_terms[i - 1];
        for (i = 1; i <= num_terms; i++) {
            j = starting_pos[a[i].col]++;
            b[j].row = a[i].col;
            b[j].col = a[i].row;
            b[j].value = a[i].value;
        }
    }
}

void mmult(term a[], term b[], term d[]) {
    /* Multiply two sparse matrices */
    int i, j, column, totalB = b[0].value, totalD = 0;
    int rowsA = a[0].row, colsA = a[0].col, totalA = a[0].value, colsB = b[0].col;
    int rowBegin = 1, row = a[1].row, sum = 0;
    int newB[MAX_TERMS][3];

    if (colsA != b[0].row) {
        fprintf(stderr, "Incompatible matrices\n");
        exit(EXIT_FAILURE);
    }

    fastTranspose(b, newB);

    /* Set boundary conditions */
    a[totalA + 1].row = rowsA;
    newB[totalB + 1][0] = colsB;
    newB[totalB + 1][1] = 0;
    newB[totalB + 1][2] = 0;

    for (i = 1; i <= totalA;) {
        column = newB[1][0];
        for (j = 1; j <= totalB + 1;) {
            /* Multiply the row of A and the column of B */
            if (a[i].row != row) {
                if (sum)
                    storeSum(d, &totalD, row, column, &sum);
                i = rowBegin;
                for (; newB[j][0] == column; j++)
                    ;
                column = newB[j][0];
            } else if (newB[j][0] != column) {
                if (sum)
                    storeSum(d, &totalD, row, column, &sum);
                i = rowBegin;
                column = newB[j][0];
            } else {
                switch (COMPARE(a[i].col, newB[j][1])) {
                case -1: /* Move to the next term of A */
                    i++;
                    break;
                case 0: /* Add term, move to next terms of A and B */
                    sum += (a[i++].value * newB[j++][2]);
                    break;
                case 1: /* Move to the next term of B */
                    j++;
                }
            }
        } /* End of for j loop */

        for (; a[i].row == row; i++)
            ;
        rowBegin = i;
        row = a[i].row;
    } /* End of for i loop */

    d[0].row = rowsA;
    d[0].col = colsB;
    d[0].value = totalD;
}

void storeSum(term d[], int *totalD, int row, int column, int *sum) {
    /* if *sum != 0, then it along with its row and column position is stored
            as the *totalD+1 entry in d */
    if (*sum) {
        if (*totalD < MAX_TERMS) {
            d[++*totalD].row = row;
            d[*totalD].col = column;
            d[*totalD].value = *sum;
            *sum = 0;
        } else {
            fprintf(stderr, "Number of terms in product exceeds %d\n", MAX_TERMS);
            exit(EXIT_FAILURE);
        }
    }
}

int main() {
    // Initialize matrices a and b
    term a[MAX_TERMS] = {{3, 3, 3}, {1, 1, 2}, {1, 2, 3}, {2, 2, 4}};
    term b[MAX_TERMS] = {{3, 3, 3}, {1, 1, 2}, {2, 1, 3}, {2, 2, 4}};

    term d[MAX_TERMS];

    // Multiply matrices a and b
    mmult(a, b, d);

    // Print the resulting matrix d
    printf("Resulting matrix after multiplication:\n");
    for (int i = 0; i <= d[0].value; i++) {
        printf("%d %d %d\n", d[i].row, d[i].col, d[i].value);
    }

    return 0;
}
