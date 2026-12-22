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

    char arr2[80];

    while (1) {
        // Open FIFO for writing only
        fd = open(myfifo, O_WRONLY);

        // Take input from the user (arbitrary numbers)
        printf("Enter numbers (space-separated, LIFO or type 'exit' to quit): ");
        fgets(arr2, 80, stdin);

        // Exit condition
        if (strcmp(arr2, "exit\n") == 0) {
            printf("Writer exiting...\n");
            close(fd);
            break;
        }

        // Reverse the order of input for LIFO processing
        int len = strlen(arr2);
        for (int i = 0; i < len / 2; i++) {
            char temp = arr2[i];
            arr2[i] = arr2[len - i - 2]; // Exclude the newline character
            arr2[len - i - 2] = temp;
        }

        // Write the reversed string to FIFO and close it
        write(fd, arr2, strlen(arr2) + 1);
        close(fd); // Close FIFO after each write to flush data
    }
    return 0;
}
