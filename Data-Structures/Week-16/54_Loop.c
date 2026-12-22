#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_JOBS 500

typedef struct Node {
    int job;
    struct Node* next;
} Node;

void addEdge(Node* adjList[], int src, int dest) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->job = dest;
    newNode->next = adjList[src];
    adjList[src] = newNode;
}

int canFinish(int numJobs, int prerequisites[][2], int prerequisitesSize) {
    Node* adjList[MAX_JOBS] = {NULL};
    int inDegree[MAX_JOBS] = {0};
    int i;

    for (i = 0; i < prerequisitesSize; i++) {
        int src = prerequisites[i][1];
        int dest = prerequisites[i][0];
        addEdge(adjList, src, dest);
        inDegree[dest]++;
    }

    int queue[MAX_JOBS], front = 0, rear = 0;
    for (i = 0; i < numJobs; i++) {
        if (inDegree[i] == 0) {
            queue[rear++] = i;
        }
    }

    int processedJobs = 0;
    while (front < rear) {
        int job = queue[front++];
        processedJobs++;

        Node* node = adjList[job];
        while (node != NULL) {
            inDegree[node->job]--;
            if (inDegree[node->job] == 0) {
                queue[rear++] = node->job;
            }
            node = node->next;
        }
    }

    // Free allocated memory
    for (i = 0; i < numJobs; i++) {
        Node* node = adjList[i];
        while (node != NULL) {
            Node* temp = node;
            node = node->next;
            free(temp);
        }
    }

    return processedJobs == numJobs;
}

int getJobIndex(char job) {
    if (isdigit(job)) {
        return job - '0';
    } else {
        return tolower(job) - 'a';
    }
}

int main() {
    while (1) {
        int numJobs;
        if (scanf("%d", &numJobs) != 1) {
            break;
        }
        if (numJobs == 0) {
            printf("quit\n");
            break;
        }

        int prerequisites[MAX_JOBS][2];
        int prerequisitesSize = 0;

        // Read input
        char input[1000];
        if (scanf(" %[^\n]", input) != 1) {
            break;
        }

        char* token = strtok(input, ",");
        while (token != NULL) {
            char src, dest;
            if (sscanf(token, " %c %c", &src, &dest) == 2) {
                prerequisites[prerequisitesSize][0] = getJobIndex(dest);
                prerequisites[prerequisitesSize][1] = getJobIndex(src);
                prerequisitesSize++;
            }
            token = strtok(NULL, ",");
        }

        if (canFinish(numJobs, prerequisites, prerequisitesSize)) {
            printf("true\n");
        } else {
            printf("false\n");
        }
    }

    return 0;
}
