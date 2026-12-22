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

int dfs(int start, int target, int visited[], Node* adjList[]) {
    if (start == target) {
        return 1;
    }
    visited[start] = 1;
    Node* node = adjList[start];
    while (node != NULL) {
        if (!visited[node->job]) {
            if (dfs(node->job, target, visited, adjList)) {
                return 1;
            }
        }
        node = node->next;
    }
    return 0;
}

int checkPrerequisite(int numJobs, int prerequisites[][2], int prerequisitesSize, int jobA, int jobB) {
    Node* adjList[MAX_JOBS] = {NULL};
    int i;

    for (i = 0; i < prerequisitesSize; i++) {
        int src = prerequisites[i][0];
        int dest = prerequisites[i][1];
        addEdge(adjList, src, dest);
    }

    int visited[MAX_JOBS] = {0};
    return dfs(jobA, jobB, visited, adjList);
}

int getJobIndex(char job) {
    if (isdigit(job)) {
        return job - '0';
    } else {
        return tolower(job) - 'a';
    }
}

void printResult(int isPrerequisite) {
    if (isPrerequisite) {
        printf("YES\n");
    } else {
        printf("NO\n");
    }
}

int main() {
    while (1) {
        int numJobs;
        scanf("%d", &numJobs);
        if (numJobs == 0) {
            printf("quit\n");
            break;
        }

        int prerequisites[MAX_JOBS][2];
        int prerequisitesSize = 0;

        char input[1000];
        scanf(" %[^\n]", input);

        char* token = strtok(input, ",");
        while (token != NULL) {
            char jobA, jobB;
            sscanf(token, " %c %c", &jobA, &jobB);
            prerequisites[prerequisitesSize][0] = getJobIndex(jobA);
            prerequisites[prerequisitesSize][1] = getJobIndex(jobB);
            prerequisitesSize++;
            token = strtok(NULL, ",");
        }

        int validSchedule = 1;
        for (int i = 0; i < numJobs; i++) {
            for (int j = 0; j < numJobs; j++) {
                if (i != j && checkPrerequisite(numJobs, prerequisites, prerequisitesSize, i, j) && checkPrerequisite(numJobs, prerequisites, prerequisitesSize, j, i)) {
                    validSchedule = 0;
                    break;
                }
            }
            if (!validSchedule) break;
        }

        printf("%s\n", validSchedule ? "true" : "false");

        if (validSchedule) {
            while (1) {
                scanf(" %[^\n]", input);
                if (strcmp(input, "0") == 0) {
                    printf("quit\n");
                    break;
                }

                char jobA, jobB;
                if (sscanf(input, " %c %c", &jobA, &jobB) == 2) {
                    int isPrerequisite = checkPrerequisite(numJobs, prerequisites, prerequisitesSize, getJobIndex(jobA), getJobIndex(jobB));
                    printResult(isPrerequisite);
                }
            }
            break;
        }
    }

    return 0;
}
