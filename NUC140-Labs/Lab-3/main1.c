//
// LCD_keypad : 3x3 keypad input and display on LCD
//
// EVB : Nu-LB-NUC140
// MCU : NUC140VE3CN  (LQPF-100)
#include <stdio.h>
#include "NUC100Series.h"
#include "MCU_init.h"
#include "SYS_init.h"
#include "LCD.h"
#include "Scankey.h"
#include <stdlib.h>
#include <Seven_Segment.h>

void Display_7seg(int digit, int digit1){
	CloseSevenSegment();
	ShowSevenSegment(3, digit1);
	CLK_SysTickDelay(5000);
	
	CloseSevenSegment();
	ShowSevenSegment(0, digit);
	CLK_SysTickDelay(5000);
}

int main(void)
{
	char Text[16] = "                ";
	uint8_t keyin;
	int light1 = 0, light2 = 0, state = 0, click = 0;
	SYS_Init();

	init_LCD();
	clear_LCD();
	
	OpenSevenSegment();
	OpenKeyPad();	              // initialize 3x3 keypad
	
	while(1)
	{
		int key = ScanKey();
		if (key == 0){
			if (click == 0) click = 1;
		}
		else if (key != 0){
			if (click == 1){
				if (state == 1){
					light1 = key;
					state = 0;
					sprintf(Text, "%d + %d = %d", light1, light2, light1+light2);
					print_Line(0, Text);
					sprintf(Text, "%d - %d = %d", light1, light2, light1-light2);
					print_Line(1, Text); 
					sprintf(Text, "%d * %d = %d", light1, light2, light1*light2);
					print_Line(2, Text); 
					sprintf(Text, "%d / %d = %d", light1, light2, light1/light2);
					print_Line(3, Text); 
				}
				else {
					light2 = key;
					light1 = 0;
					state = 1;
				}
				click = 0;
			}
		}
		Display_7seg(light1, light2);
		
		
		
		//sprintf(Text,"%d&&%d = %d", 1,0,0); // print scankey input to string		
    //sprintf(Text+10,"Hello"); // print scankey input to string
		//print_Line(1, Text);         // display string on LCD
		//printS(0, 32, "Hello");
		//printS(80, 32, "World");
		//printC(0,48,'H');
		//printC(3*8,48,'i');
		CLK_SysTickDelay(500); 	   // delay 																	 

	}
}

