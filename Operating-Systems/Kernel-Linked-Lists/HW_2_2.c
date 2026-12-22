#include <linux/string.h>
#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/list.h>
#include <linux/slab.h>

// CHANGE THE VARIABLES TO MAKE IT SUITABLE FOR STORING GRADE RELATED INFORMATION
struct student {
    char name[20];
    int id;
    int chinese_score;
    int math_score;
    int english_score;
    struct list_head list; 
};

static LIST_HEAD(student_list);

int simple_init(void) {
    struct student *person1, *person2, *person3, *person4, *person5;
    struct student *new_student1, *new_student2;
    struct student *ptr, *tmp;

    // CHANGED TO CODE TO CONTAIN THE STUDENTS GRADES
    person1 = kmalloc(sizeof(*person1), GFP_KERNEL);
    person1->id = 1330521;
    person1->chinese_score = 90;
    person1->math_score = 60;
    person1->english_score = 70;
    strcpy(person1->name, "阿傑");

    person2 = kmalloc(sizeof(*person2), GFP_KERNEL);
    person2->id = 1330522;
    person2->chinese_score = 95;
    person2->math_score = 50;
    person2->english_score = 80;
    strcpy(person2->name, "小明");

    person3 = kmalloc(sizeof(*person3), GFP_KERNEL);
    person3->id = 1330523;
    person3->chinese_score = 75;
    person3->math_score = 60;
    person3->english_score = 90;
    strcpy(person3->name, "老王");

    person4 = kmalloc(sizeof(*person4), GFP_KERNEL);
    person4->id = 1330524;
    person4->chinese_score = 55;
    person4->math_score = 50;
    person4->english_score = 60;
    strcpy(person4->name, "阿承");

    person5 = kmalloc(sizeof(*person5), GFP_KERNEL);
    person5->id = 1330525;
    person5->chinese_score = 90;
    person5->math_score = 80;
    person5->english_score = 90;
    strcpy(person5->name, "阿信");

    // CHANGED VARIABLE NAME
    INIT_LIST_HEAD(&person1->list);
    list_add_tail(&person1->list, &student_list);
    list_add_tail(&person2->list, &student_list);
    list_add_tail(&person3->list, &student_list);  // 老王
    list_add_tail(&person4->list, &student_list);  // 阿承
    list_add_tail(&person5->list, &student_list);  // 阿信

    // REMOVE "老王" FROM THE LIST
    list_for_each_entry_safe(ptr, tmp, &student_list, list) {
        if (strcmp(ptr->name, "老王") == 0) {
            printk(KERN_INFO "Removing: %s\n", ptr->name);
            list_del(&ptr->list); 
            kfree(ptr);            
        }
    }

    // ADD "小雷"
    new_student1 = kmalloc(sizeof(*new_student1), GFP_KERNEL);
    new_student1->id = 1330421;
    new_student1->chinese_score = 20;
    new_student1->math_score = 80;
    new_student1->english_score = 70;
    strcpy(new_student1->name, "小雷");

    // ADD"大分"
    new_student2 = kmalloc(sizeof(*new_student2), GFP_KERNEL);
    new_student2->id = 1330422;
    new_student2->chinese_score = 50;
    new_student2->math_score = 10;
    new_student2->english_score = 10;
    strcpy(new_student2->name, "大分");

    // INSERT "小雷" AND "大分" BETWEEN "阿承" AND "阿信"
    list_for_each_entry(ptr, &student_list, list) {
        if (strcmp(ptr->name, "阿承") == 0) {
            list_add_tail(&new_student1->list, &ptr->list);  // ADD 小雷 AFTER 阿承
        } else if (strcmp(ptr->name, "小雷") == 0) {
            list_add_tail(&new_student2->list, &ptr->list);  // ADD 大分 AFTER 小雷
        }
    }

    // PRINT THE UPDATED INFORMATION
    printk(KERN_INFO "loading module\n");
    list_for_each_entry(ptr, &student_list, list) {
        printk(KERN_INFO "姓名: %s, 學號: %d, 國文分數: %d, 數學分數: %d, 英文分數: %d\n",
               ptr->name, ptr->id, ptr->chinese_score, ptr->math_score, ptr->english_score);
    }

    return 0;
}

void simple_exit(void) {
    struct student *ptr, *next;
    list_for_each_entry_safe(ptr, next, &student_list, list) {
        list_del(&ptr->list); 
        kfree(ptr);  
    }

    printk(KERN_INFO "Removing module\n");
}

module_init(simple_init); 
module_exit(simple_exit);  

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Kernel Module for Student List");
MODULE_AUTHOR("Levan Richards");
