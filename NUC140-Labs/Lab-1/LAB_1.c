#include <stdio.h>
#include "NUC100Series.h"
#include "MCU_init.h"
#include "SYS_init.h"


int main(void) {
	SYS_Init();
    
    // 設定 mode
    GPIO_SetMode(PC, BIT12, GPIO_MODE_OUTPUT);
    GPIO_SetMode(PC, BIT13, GPIO_MODE_OUTPUT);
    GPIO_SetMode(PC, BIT14, GPIO_MODE_OUTPUT);
    GPIO_SetMode(PC, BIT15, GPIO_MODE_OUTPUT);
	
    while (1){
				CLK_SysTickDelay(300000);
        PC15 = 0;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
				CLK_SysTickDelay(300000);
        PC14 = 0;
				PC13 = 1;
				PC12 = 1;
				PC15 = 1;
				CLK_SysTickDelay(300000);
        PC13 = 0;
				PC12 = 1;
				PC14 = 1;
				PC15 = 1;
				CLK_SysTickDelay(300000);
        PC12 = 0;
				PC13 = 1;
				PC14 = 1;
				PC15 = 1;
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
				// 6
				CLK_SysTickDelay(300000);
        PC15 = 0;
				PC14 = 0;
				PC13 = 0;
				PC12 = 0;
				
				// 7
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
				// 8
				CLK_SysTickDelay(300000);
        PC15 = 0;
				PC14 = 0;
				PC13 = 0;
				PC12 = 0;
				// 9
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 1;
				PC12 = 0;
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 0;
				PC12 = 1;
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 0;
				PC13 = 1;
				PC12 = 1;
				CLK_SysTickDelay(300000);
        PC15 = 0;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
				// 13
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
				// 14
				CLK_SysTickDelay(300000);
        PC15 = 0;
				PC14 = 0;
				PC13 = 0;
				PC12 = 0;
				// 15
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
				// 16
				CLK_SysTickDelay(300000);
        PC15 = 0;
				PC14 = 0;
				PC13 = 0;
				PC12 = 0;
				// 17
				CLK_SysTickDelay(300000);
        PC15 = 1;
				PC14 = 1;
				PC13 = 1;
				PC12 = 1;
    }
}
