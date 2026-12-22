#include <stdio.h>
#include <stdlib.h>
#include <pthread.h>
#include <time.h>
#include <unistd.h>

// Define state
#define EATING 0
#define THINKING 1
#define STATE int

// Declare state and chopstick
STATE state[5];
int chopstick[5];

// Declare pthread_mutex_t and pthread_cond_t
pthread_mutex_t mutex;
pthread_cond_t con_var[5]; // Each philosopher has their own condition variable

// Add counter to track how many times each philosopher has eaten
int eating_count[5];
#define MAX_EATING_COUNT 3 // Define how many times each philosopher should eat

// Declare subroutines
void *at_table(void *i);
void test(int philosopher_number);
void pickup_chopstick(int philosopher_number);
void return_chopstick(int philosopher_number);
void eating();

int main(int argc, const char *argv[]) {
    // Initialize THINKING state, chopsticks, and counters
    for (int i = 0; i < 5; ++i) {
        chopstick[i] = 1;
        state[i] = THINKING;
        eating_count[i] = 0;
        pthread_cond_init(&con_var[i], NULL); // Initialize condition variable for each philosopher
    }

    srand(time(NULL)); // Seed random number generator

    // Initialize mutex
    pthread_mutex_init(&mutex, NULL);

    pthread_t philosopher[5];

    // Create philosopher threads
    for (int i = 0; i < 5; ++i) {
        pthread_create(&philosopher[i], NULL, at_table, (void *)(intptr_t)i);
    }

    // Wait for all threads to complete
    for (int i = 0; i < 5; ++i) {
        pthread_join(philosopher[i], NULL);
    }

    return 0;
}

void pickup_chopstick(int philosopher_number) {
    pthread_mutex_lock(&mutex);

    // Wait until both chopsticks are available
    while (!(chopstick[philosopher_number] && chopstick[(philosopher_number + 1) % 5])) {
        pthread_cond_wait(&con_var[philosopher_number], &mutex);
    }

    // Update state and chopsticks
    state[philosopher_number] = EATING;
    chopstick[philosopher_number] = 0;
    chopstick[(philosopher_number + 1) % 5] = 0;

    printf("%d is picking\n", philosopher_number);
    printf("The philosopher %d is eating\n", philosopher_number);
    printf("And the state of all philosophers:\n\n");
    for (int i = 0; i < 5; ++i) {
        printf("Philosopher %d is %s\n", i, state[i] == EATING ? "1" : "0");
    }
    printf("\n");

    eating_count[philosopher_number]++; // Increment eating count

    // Test other philosophers
    test(philosopher_number);

    pthread_mutex_unlock(&mutex);
}

void return_chopstick(int philosopher_number) {
    pthread_mutex_lock(&mutex);

    // Update chopsticks and state
    chopstick[philosopher_number] = 1;
    chopstick[(philosopher_number + 1) % 5] = 1;
    state[philosopher_number] = THINKING;

    // Signal the next philosopher waiting
    pthread_cond_signal(&con_var[(philosopher_number + 4) % 5]); // Prioritize the neighbor

    // Check if all philosophers have eaten enough
    int all_done = 1;
    for (int i = 0; i < 5; ++i) {
        if (eating_count[i] < MAX_EATING_COUNT) {
            all_done = 0;
            break;
        }
    }

    if (all_done) {
        printf("Philosopher dining problem solved\n");
        exit(0); // Exit the program once all philosophers have eaten enough
    }

    pthread_mutex_unlock(&mutex);
}

void eating() {
    // Simulate eating time
    int time = rand() % 2 + 1;
    sleep(time);
}

void *at_table(void *i) {
    int philosopher_number = (intptr_t)i;

    while (1) {
        pickup_chopstick(philosopher_number);
        eating();
        return_chopstick(philosopher_number);
    }
    return NULL;
}

void test(int philosopher_number) {
    // Ensure no two adjacent philosophers are eating
    for (int i = 0; i < 5; ++i) {
        if (state[i] == EATING && state[(i + 1) % 5] == EATING) {
            printf("Error: Adjacent philosophers %d and %d are both EATING!\n", i, (i + 1) % 5);
            exit(1);
        }
    }
}
