#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/proc_fs.h>
#include <linux/sched/signal.h>
#include <linux/init.h>

// 進入 kernel module
static int hello_init(void)
{   
    // 宣告兩個 task_struct 指標
    // struct task_struct *pp; Unused
    struct task_struct *p;

    printk("Hello, world!\n");
    // 顯示上方欄位
    printk(KERN_ALERT "State\t\tPriority\tPolicy\tpid\ttask\n"); // Modified this line to add pid, state, priority and policy.

    // 遍歷所有 task_struct *pp
    // for_each_process(pp) {
    //     if (pp->mm == NULL) {
    //         printk(KERN_ALERT "%s\t%d\t\n", pp->comm, pp->pid);
    //     }
    // } // Not necessary so removed this.

    // 遍歷所有 task_struct *p
    for_each_process(p) {
        printk(KERN_INFO "%ld\t%d\t%d\t%d\t%s\n", p->state, p->prio, p->policy, p->pid, p->comm); // Modified this to print the statements in order.
    }

    return 0;
}

// 離開 kernel module
static void hello_exit(void)
{
    printk(KERN_INFO "Good-bye!\n");
}

// 定義 module 進入, 離開
module_init(hello_init);
module_exit(hello_exit);
MODULE_LICENSE("GPL");
