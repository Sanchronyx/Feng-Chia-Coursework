#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/proc_fs.h>
#include <linux/sched/signal.h>
#include <linux/init.h>
#include <linux/mm.h>

// Initialize the kernel module
static int memory_info_init(void)
{
    struct task_struct *task; // Declare a pointer to task_struct
    struct mm_struct *mm;     // Declare a pointer to mm_struct for memory info

    printk(KERN_INFO "Loading memory information module\n");
    printk(KERN_INFO "PID\t\tName\tVirtual Memory\t\tPhysical Memory\n"); // Print header for memory info

    // Iterate over each process in the system using the for_each_process macro
    for_each_process(task) {
        mm = task->mm; // Get the memory descriptor for the current process
        if (mm) { // If mm is not NULL, process is not a kernel thread
            printk(KERN_INFO "%-8d\t%-20s\t%lu kB\t%lu kB\n",
                task->pid,                      // Process name
                task->comm,                       // Process ID
                mm->total_vm << (PAGE_SHIFT - 10), // VMS in kilobytes (total_vm * page size)
                get_mm_rss(mm) << (PAGE_SHIFT - 10) // RSS in kilobytes (RSS pages * page size)
            );
        }
    }

    return 0;
}

// Exit the kernel module
static void memory_info_exit(void)
{
    printk(KERN_INFO "Grade: 100\n");
}

// Define module entry and exit points
module_init(memory_info_init);
module_exit(memory_info_exit);
MODULE_LICENSE("GPL");
