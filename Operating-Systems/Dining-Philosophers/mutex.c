#include <stdio.h>
#include <stdlib.h>
#include <semaphore.h>
#include <pthread.h>
#include <time.h>
#include <unistd.h>

// Define state
#define EATING 0
#define THINKING 1
#define STATE int

// 聲明狀態和筷子
STATE state[7];
int chopstick[7];

// 聲明 pthread_mutex_t 和 pthread_cond_t
pthread_mutex_t mutex;
pthread_cond_t con_var;

// 聲明子程式
void *at_table(void* i);
void test();
void pickup_chopstick(int philosopher_number);
void return_chopstick(int philosopher_number);
void eating();

int main(int argc, const char * argv[]) {
// 初始化 THINKING state 和 chopsticks
for (int i = 0; i < 7; ++i) {
chopstick[i] = 1;
state[i] = THINKING;
}

// 種子隨機數產生器
srand(time(NULL));

// 初始化 mutex 和 condition variable
pthread_mutex_init(&mutex, NULL);
pthread_cond_init(&con_var, NULL);

pthread_t philosopher[7];

// 創造哲學家threads
for (int i = 0; i < 7; ++i) {
pthread_create(&philosopher[i], NULL, at_table, (void *) (intptr_t)i);
}

// 等待所有執行緒完成
for (int i = 0; i < 7; ++i) {
pthread_join(philosopher[i], NULL);
}

return 0;
}

void pickup_chopstick(int philosopher_number) {
printf("%d is picking\n", philosopher_number);

// 鎖mutex
pthread_mutex_lock(&mutex);

// 等到筷子可用
while (!(chopstick[philosopher_number] && chopstick[(philosopher_number + 1) % 7])) {
pthread_cond_wait(&con_var, &mutex);
}

// 更新狀態和筷子
state[philosopher_number] = EATING;
chopstick[philosopher_number] = 0;
chopstick[(philosopher_number + 1) % 7] = 0;

printf("The philosopher %d is eating\n", philosopher_number);
printf("And the state of all philosophers:\n\n");
for (int i = 0; i < 7; ++i) {
printf("Philosopher %d is %s\n", i, state[i] == EATING ? "1" : "0");
}
printf("\n");

// 測試其他哲學家
test();

// 鎖mutex
pthread_mutex_unlock(&mutex);
}

void return_chopstick(int philosopher_number) {
// 鎖mutex
pthread_mutex_lock(&mutex);

// 更新筷子和狀態
chopstick[philosopher_number] = 1;
chopstick[(philosopher_number + 1) % 7] = 1;
state[philosopher_number] = THINKING;

// 訊號條件變數
pthread_cond_signal(&con_var);

// 鎖mutex
pthread_mutex_unlock(&mutex);
}

void eating() {
// 模擬進食時間
int time = rand() % 2 + 1;
sleep(time);
}

void *at_table(void* i) {
int philosopher_number = (intptr_t)i;

while (1) {
pickup_chopstick(philosopher_number);
eating();
return_chopstick(philosopher_number);
}
return NULL;
}

void test() {
// 確保沒有兩個相鄰的哲學家在吃東西
for (int i = 0; i < 7; ++i) {
if (state[i] == EATING && state[(i + 1) % 7] == EATING) {
printf("Error: Adjacent philosophers %d and %d are both EATING!\n", i, (i + 1) % 7);
exit(1);
}
}
}