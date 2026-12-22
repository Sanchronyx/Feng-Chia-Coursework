
#include <stdio.h>
#include "NUC100Series.h"
#include "MCU_init.h"
#include "SYS_init.h"
#include "LCD.h"
#include "Scankey.h"
#include "Seven_Segment.h"
#include <stdlib.h>
#include <string.h>

void Display_7seg(uint16_t a, uint16_t b, uint16_t c, uint16_t d,int pc12,int pc13,int pc14,int pc15)
{
	uint8_t digit;
	CloseSevenSegment();
	ShowSevenSegment(3, a);
	PC12 = pc12;PC13 = pc13;PC14 = pc14;PC15 = pc15;
	CLK_SysTickDelay(5000);

	CloseSevenSegment();
	ShowSevenSegment(2, b);
	PC12 = pc12;PC13 = pc13;PC14 = pc14;PC15 = pc15;
	CLK_SysTickDelay(5000);

	CloseSevenSegment();
	ShowSevenSegment(1, c);
	PC12 = pc12;PC13 = pc13;PC14 = pc14;PC15 = pc15;
	CLK_SysTickDelay(5000);

	CloseSevenSegment();
	ShowSevenSegment(0, d);
	PC12 = pc12;PC13 = pc13;PC14 = pc14;PC15 = pc15;
	CLK_SysTickDelay(5000);
}


int main(void)
{
	char Text[16] = "                ";
	uint8_t keyin;
	uint16_t ans[4] = {0};
	uint16_t ent[4] = {0};
	uint16_t last = 0;
	int times = 0;
	int i = 0;
	int result = 0;
	int j;
	int count=0;
	int cor = 0;
	int pc12=1,pc13=1, pc14=1,pc15=1;
	int flag = 0;

	SYS_Init();

	GPIO_SetMode(PC, BIT12, GPIO_MODE_OUTPUT);
	GPIO_SetMode(PC, BIT13, GPIO_MODE_OUTPUT);
	GPIO_SetMode(PC, BIT14, GPIO_MODE_OUTPUT);
	GPIO_SetMode(PC, BIT15, GPIO_MODE_OUTPUT);

	init_LCD();
	clear_LCD();

	OpenKeyPad();
	OpenSevenSegment();


	while (1)
	{	
		count ++;
		keyin = ScanKey();
		Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
		
		if(flag == 1){
			pc12 = 0;pc13 = 1;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 0;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 0;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 1;pc15 = 0;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 0;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 0;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 0;pc13 = 1;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 0;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 0;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 1;pc15 = 0;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 0;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 0;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 0;pc13 = 1;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								
			pc12 = 1;pc13 = 1;pc14 = 1;pc15 = 1;
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
		}

		if (keyin != last)
		{
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
			if (keyin != 0)
			{
				switch (keyin)
				{
					case 1:
						if (times < 4)
						{
							if (i < 4)
							{
								ent[i] = keyin;
								sprintf(Text + i, "%d", ent[i]);
								print_Line(times, Text);
								i++;
							}
						}
						break;
					case 2:
						if (times < 4)
						{
							if (i < 4)
							{
								ent[i] = keyin;
								sprintf(Text + i, "%d", ent[i]);
								print_Line(times, Text);
								i++;
							}
						}
						break;
					case 3:
						if (times < 4)
						{
							if (i < 4)
							{
								ent[i] = keyin;
								sprintf(Text + i, "%d", ent[i]);
								print_Line(times, Text);
								i++;
							}
						}
						break;
					case 4:
						if (times < 4)
						{
							if (i < 4)
							{
								ent[i] = keyin;
								sprintf(Text + i, "%d", ent[i]);
								print_Line(times, Text);
								i++;
							}
						}
						break;
					case 5:
						if (times < 4)
						{
							if (i < 4)
							{
								ent[i] = keyin;
								sprintf(Text + i, "%d", ent[i]);
								print_Line(times, Text);
								i++;
							}
						}
						break;
					case 6:
						if (times < 4)
						{
							if (i < 4)
							{
								ent[i] = keyin;
								sprintf(Text + i, "%d", ent[i]);
								print_Line(times, Text);
								i++;
							}
						}
						break;
					case 7:
						srand(count);
						ans[0] = rand() % (6 - 1 + 1) + 1;
						ans[1] = rand() % (6 - 1 + 1) + 1;
						ans[2] = rand() % (6 - 1 + 1) + 1;
						ans[3] = rand() % (6 - 1 + 1) + 1;
						Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
						break;
					case 8:
						clear_LCD();
						i = 0;
						cor = 0;
						result = 0;
						times = 0;
						ent[0] = 0;
						ent[1] = 0;
						ent[2] = 0;
						ent[3] = 0;
						break;
					case 9:
						if (times < 4)
						{
							for (j = 0; j < 4; j++)
							{
								if (ans[j] == ent[j])
								{
									cor ++;
								}
								else if (ent[j] == 0)
								{
									result ++;
								}
							}

							if (cor == 4)
							{
								sprintf(Text + 4, "    PASS");
								print_Line(times, Text);
								flag = 1;
							}
							else if(result == 4)
							{
								print_Line(times, "        NULL");
								Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								flag = 0;
							}
							else{
								printC(64,times*16,'E');
								printC(72,times*16,'R');
								printC(80,times*16,'R');
								printC(88,times*16,'O');
								printC(96,times*16,'R');
								pc12 = 0;pc13 = 0;pc14 = 0;pc15 = 0;
								Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								pc12 = 1;pc13 = 1;pc14 = 1;pc15 = 1;
								Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
								flag = 0;
							}
							times++;
							i = 0;
							cor = 0;
							result = 0;
							ent[0] = 0;
							ent[1] = 0;
							ent[2] = 0;
							ent[3] = 0;
						}
						break;
				}
			}
			Display_7seg(ans[0], ans[1], ans[2], ans[3],pc12,pc13,pc14,pc15);
		}
		last = keyin;
	}
}