#include <stdio.h>
#include <limits.h>

int main() {
    int n, i, j, time = 0, completed = 0, shortest = 0, finish_time;
    float avg_wait_time = 0, avg_turnaround_time = 0;

    printf("Enter the number of processes: ");
    scanf("%d", &n);

    int arrival_time[n], burst_time[n], remaining_time[n];
    int wait_time[n], turnaround_time[n];
    int is_completed[n]; // Keeps track of completed processes

    for (i = 0; i < n; i++) {
        printf("Enter arrival time and burst time for process P%d: ", i + 1);
        scanf("%d%d", &arrival_time[i], &burst_time[i]);
        remaining_time[i] = burst_time[i]; // Initialize remaining times
        is_completed[i] = 0; // Initialize all processes as not completed
    }

    // SRTF Logic
    while (completed < n) {
        shortest = -1;
        int min_remaining_time = INT_MAX;

        // Find the process with the shortest remaining time at the current time
        for (i = 0; i < n; i++) {
            if (arrival_time[i] <= time && !is_completed[i] && remaining_time[i] < min_remaining_time) {
                min_remaining_time = remaining_time[i];
                shortest = i;
            }
        }

        if (shortest == -1) {
            time++; // No process available at this time
            continue;
        }

        // Process the shortest remaining time process
        remaining_time[shortest]--;
        time++;

        // Check if the process is completed
        if (remaining_time[shortest] == 0) {
            is_completed[shortest] = 1;
            completed++;

            finish_time = time;

            // Calculate waiting and turnaround times
            turnaround_time[shortest] = finish_time - arrival_time[shortest];
            wait_time[shortest] = turnaround_time[shortest] - burst_time[shortest];
        }
    }

    // Calculate average waiting time and turnaround time
    for (i = 0; i < n; i++) {
        avg_wait_time += wait_time[i];
        avg_turnaround_time += turnaround_time[i];
    }
    avg_wait_time /= n;
    avg_turnaround_time /= n;

    // Print the result
    printf("\nProcess\tArrival Time\tBurst Time\tWaiting Time\tTurnaround Time\n");
    for (i = 0; i < n; i++) {
        printf("P%d\t%d\t\t%d\t\t%d\t\t%d\n", i + 1, arrival_time[i], burst_time[i], wait_time[i], turnaround_time[i]);
    }

    printf("\nAverage Waiting Time: %.2f", avg_wait_time);
    printf("\nAverage Turnaround Time: %.2f\n", avg_turnaround_time);

    return 0;
}
