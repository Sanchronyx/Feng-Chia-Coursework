#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

int main() {
    int fd;
    char *myfifo = "/tmp/myfifo";

    // Create FIFO if it doesn't exist
    mkfifo(myfifo, 0666);

    char arr1[80], arr2[80];

    while (1) {
        // Open FIFO for writing only
        fd = open(myfifo, O_WRONLY);

        // Take input from the user (arbitrary numbers)
        printf("Enter numbers (space-separated, FCFS): ");
        fgets(arr2, 80, stdin);

        // Write the input string to FIFO and close it
        write(fd, arr2, strlen(arr2) + 1);
        close(fd);

        // Open FIFO for reading only
        fd = open(myfifo, O_RDONLY);

        // Read from FIFO
        read(fd, arr1, sizeof(arr1));

        // Print the read message (order is unchanged for FCFS)
        printf("FCFS Output: %s\n", arr1);
        close(fd);
    }
    return 0;
}
