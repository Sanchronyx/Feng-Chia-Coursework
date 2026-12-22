#include <linux/init.h>
#include <linux/module.h>
#include <linux/moduleparam.h>

/* Variables for the first part of the question*/
static char *name = "李則瑞";  
static char *student_ID = "student";  
static int height = 183;  
static int weight = 73;   

module_param(name, charp, 0);
module_param(student_ID, charp, 0);
module_param(height, int, 0);
module_param(weight, int, 0);

static int hello_init (void){
    int result = height * weight;
    /*Change INFO to ERR in order to change the color*/
    printk(KERN_ERR "%s %s, H*W=%d*%d=%d\n", name, student_ID, height, weight, result);
    return 0;
}

static void hello_exit(void){
    printk(KERN_INFO "Module exit. Goodbye %s %s\n", name, student_ID);
}

module_init(hello_init);
module_exit(hello_exit);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("First Homework");
MODULE_AUTHOR("李則瑞");  
