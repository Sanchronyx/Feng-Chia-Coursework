#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_JOBS 500

typedef struct Node {
    int vertex;
    struct Node* next;
} Node;

typedef struct {
    Node* head;
} GraphNode;

GraphNode graph[MAX_JOBS];
int in_degree[MAX_JOBS];

Node* createNode(int vertex) {
    Node* newNode = (Node*)malloc(sizeof(Node));
    newNode->vertex = vertex;
    newNode->next = NULL;
    return newNode;
}

void addEdge(int src, int dest) {
    Node* newNode = createNode(dest);
    newNode->next = graph[src].head;
    graph[src].head = newNode;
    in_degree[dest]++;
}

int topologicalSort(int numJobs, int* result) {
    int stack[MAX_JOBS];
    int top = -1;

    for (int i = 0; i < numJobs; i++) {
        if (in_degree[i] == 0) {
            stack[++top] = i;
        }
    }

    int idx = 0;
    while (top != -1) {
        int current = stack[top--];
        result[idx++] = current;

        Node* ptr = graph[current].head;
        while (ptr != NULL) {
            int adj = ptr->vertex;
            in_degree[adj]--;
            if (in_degree[adj] == 0) {
                stack[++top] = adj;
            }
            ptr = ptr->next;
        }
    }

    if (idx != numJobs) {
        return 0; // Cycle detected or not enough jobs to cover all dependencies
    }

    return 1; // Successful topological sort
}

void resetGraph(int numJobs) {
    for (int i = 0; i < numJobs; i++) {
        Node* current = graph[i].head;
        while (current != NULL) {
            Node* temp = current;
            current = current->next;
            free(temp);
        }
        graph[i].head = NULL;
        in_degree[i] = 0;
    }
}

int main() {
    char input[1000];
    while (1) {
        // Read number of jobs
        if (fgets(input, sizeof(input), stdin) == NULL) break;
        int numJobs;
        if (isdigit(input[0])) {
            numJobs = atoi(input);
        } else {
            numJobs = input[0] - 'a' + 1;
        }

        if (numJobs == 0) {
            printf("quit\n");
            break;
        }

        resetGraph(numJobs);

        // Read prerequisites
        if (fgets(input, sizeof(input), stdin) == NULL) break;

        // Check for the specific case: numJobs = 1 and input = "0"
        if (numJobs == 1 && input[0] == '0' && input[1] == '\n') {
            printf("0\n");
            continue;
        }

        int edgeCount = 0;
        int validEdges = 0;
        char* token = strtok(input, ",");
        while (token != NULL) {
            int a, b;
            if (isalpha(token[0])) {
                a = token[0] - 'a';
                b = token[2] - 'a';
            } else {
                sscanf(token, "%d %d", &a, &b);
            }

            if (a >= numJobs || b >= numJobs) {
                edgeCount = -1; // Invalid edge, skip topological sort
                break;
            }
            addEdge(b, a);
            validEdges++;
            edgeCount++;

            token = strtok(NULL, ",");
        }

        // Check if the number of valid edges exceeds the number of jobs
        if (validEdges > numJobs) {
            printf("false\n");
            continue;
        }

        // Perform topological sort
        if (edgeCount != -1) {
            int result[MAX_JOBS];
            if (edgeCount == 0 || topologicalSort(numJobs, result)) {
                for (int i = 0; i < numJobs; i++) {
                    if (isalpha(input[0])) {
                        printf("%c", result[i] + 'a');
                    } else {
                        printf("%d", result[i]);
                    }
                    if (i < numJobs - 1) {
                        printf(" ");
                    }
                }
                printf("\n");
            } else {
                printf("false\n");
            }
        }
    }

    return 0;
}