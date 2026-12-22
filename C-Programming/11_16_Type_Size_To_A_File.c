#include <stdio.h>
#include <string.h>
#include <stdbool.h>

#define MAX 100

int main(void){
    FILE *fptr;
    fptr = fopen("datasize.dat", "w");
    int character = sizeof(char);
    int unsignedCharacter = sizeof(unsigned char);
    int shortInteger = sizeof(short int);
    int unsignedShortInt = sizeof(unsigned short int);
    int integer = sizeof(int);
    int unsignedInteger = sizeof(unsigned int);
    int longInteger = sizeof(long int);
    int unsignedLongInteger = sizeof(unsigned long int);
    int floatNumber = sizeof(float);
    int doubleNumber = sizeof(double);
    int longDouble = sizeof(long double);

    fprintf(fptr, "Data Type\t\t\t\tSize\n");
    fprintf(fptr, "char\t\t\t\t\t%d\n", character);
    fprintf(fptr, "unsigned char\t\t\t%d\n", unsignedCharacter);
    fprintf(fptr, "short int\t\t\t\t%d\n", shortInteger);
    fprintf(fptr, "unsigned short int\t\t%d\n", unsignedShortInt);
    fprintf(fptr, "int\t\t\t\t\t\t%d\n", integer);
    fprintf(fptr, "unsigned int\t\t\t%d\n", unsignedInteger);
    fprintf(fptr, "long int\t\t\t\t%d\n", longInteger);
    fprintf(fptr, "unsigned long int\t\t%d\n", unsignedLongInteger);
    fprintf(fptr, "float\t\t\t\t\t%d\n", floatNumber);
    fprintf(fptr, "double\t\t\t\t\t%d\n", doubleNumber);
    fprintf(fptr, "long double\t\t\t\t%d\n", longDouble);
    fclose(fptr);
    return 0;
}