#include <stdio.h>

int main() {
    int n, i, j, time_quantum;
    int arrival_time[10], burst_time[10], temp[10];
    int wait_time = 0, turnaround_time = 0;
    float avg_wait_time, avg_turnaround_time;

    printf("Enter Total Number of Processes: ");
    scanf("%d", &n);

    for (i = 0; i < n; i++) {
        printf("\nEnter Details of Process[%d]\n", i + 1);

        printf("Arrival Time: ");
        scanf("%d", &arrival_time[i]);

        printf("Burst Time: ");
        scanf("%d", &burst_time[i]);

        temp[i] = burst_time[i]; // Copy burst times to a temp array
    }

    float min_avg_wait_time = 1e9; // Large initial value
    int optimal_time_quantum = 0;

    // Test different time quantum values
    for (time_quantum = 1; time_quantum <= 10; time_quantum++) {
        int x = n; // Number of remaining processes
        int total = 0, local_wait_time = 0, local_turnaround_time = 0;

        // Reset temporary burst times
        for (i = 0; i < n; i++) {
            temp[i] = burst_time[i];
        }

        // Table Header
        printf("\nTesting Time Quantum: %d\n", time_quantum);
        printf("Process\tArrival Time\tBurst Time\tTurnaround Time\tWaiting Time\n");

        while (x != 0) {
            for (i = 0; i < n; i++) {
                if (temp[i] <= time_quantum && temp[i] > 0) {
                    total += temp[i];
                    temp[i] = 0;

                    printf("P%d\t%d\t\t%d\t\t%d\t\t%d\n", i + 1, arrival_time[i], burst_time[i], total - arrival_time[i], total - arrival_time[i] - burst_time[i]);

                    local_wait_time += total - arrival_time[i] - burst_time[i];
                    local_turnaround_time += total - arrival_time[i];
                    x--;
                } else if (temp[i] > 0) {
                    temp[i] -= time_quantum;
                    total += time_quantum;
                }
            }
        }

        avg_wait_time = (float)local_wait_time / n;
        avg_turnaround_time = (float)local_turnaround_time / n;

        printf("\nAverage Waiting Time: %.2f", avg_wait_time);
        printf("\nAverage Turnaround Time: %.2f\n", avg_turnaround_time);

        // Check if this quantum gives the smallest average waiting time
        if (avg_wait_time < min_avg_wait_time) {
            min_avg_wait_time = avg_wait_time;
            optimal_time_quantum = time_quantum;
        }
    }

    printf("\nOptimal Time Quantum: %d with Minimum Average Waiting Time: %.2f\n", optimal_time_quantum, min_avg_wait_time);

    return 0;
}
