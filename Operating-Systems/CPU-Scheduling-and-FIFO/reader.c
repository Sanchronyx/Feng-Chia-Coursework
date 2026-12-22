#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <string.h>

int main() {
    int fd;
    char buf[80];
    char *myfifo = "/tmp/myfifo";

    // Create FIFO if it doesn't exist
    mkfifo(myfifo, 0666);

    // Open FIFO for reading
    fd = open(myfifo, O_RDONLY);

    // Read from FIFO
    ssize_t bytesRead = read(fd, buf, sizeof(buf) - 1);
    if (bytesRead > 0) {
        buf[bytesRead] = '\0'; // Null-terminate the string
        printf("Reader received: %s\n", buf);
    } else {
        printf("No data received.\n");
    }

    close(fd); // Close FIFO after reading
    return 0; // Exit after reading one message
}
