#include <stdio.h>

#define MAX_COL 100 // Define your maximum number of columns here
#define MAX_TERMS 100 // Define your maximum number of terms here

typedef struct {
    int row;
    int col;
    int value;
} term;

void fast_transpose(term a[], term b[]) {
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

int main() {
    term a[MAX_TERMS], b[MAX_TERMS];

    // Sample initialization of matrix a
    int num_rows, num_cols;
    printf("Enter the number of rows and columns of the matrix: ");
    scanf("%d %d", &num_rows, &num_cols);
    int num_nonzero = 0;
    printf("Enter the elements of the matrix (row, column, value):\n");
    for (int i = 0; i < num_rows; i++) {
        for (int j = 0; j < num_cols; j++) {
            int value;
            scanf("%d", &value);
            if (value != 0) {
                a[++num_nonzero].row = i;
                a[num_nonzero].col = j;
                a[num_nonzero].value = value;
            }
        }
    }
    a[0].row = num_rows;
    a[0].col = num_cols;
    a[0].value = num_nonzero;

    fast_transpose(a, b);

    // Print out the resulting matrix after transpose
    printf("Resulting matrix after transpose:\n");
    for (int i = 0; i <= b[0].value; i++) {
        printf("%d %d %d\n", b[i].row, b[i].col, b[i].value);
    }

    return 0;
}
