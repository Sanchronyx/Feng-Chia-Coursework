#include <stdio.h>
#include "NUC100Series.h"
#include "MCU_init.h"
#include "SYS_init.h"
#include "Seven_Segment.h"
#include "Scankey.h"

// Function to display digits on 7-segment LEDs
void Display_7seg(int value[4])
{
    for (int i = 0; i < 4; i++) {
        CloseSevenSegment();                // Clear the segment display
        ShowSevenSegment(3 - i, value[i]);  // Display the digit on the correct segment (left to right)
        CLK_SysTickDelay(5000);             // Delay for visibility
    }
}

// Function to clear all digits
void Clear_7seg(int value[4])
{
    for (int i = 0; i < 4; i++) {
        value[i] = 0; // Clear all digits
    }
    Display_7seg(value); // Update the display
}

int main(void)
{
    int a[4] = {0, 0, 0, 0};  // Array to hold the 4 digits
    int key = 0, lastKey = 0;  // Key and previous key pressed
    SYS_Init();                // System initialization
    OpenSevenSegment();        // Initialize 7-segment display
    OpenKeyPad();              // Initialize keypad

    while (1) {
        key = ScanKey();  // Read the current key pressed
        
        // Handle keypad inputs
        if (key == 1 || key == 2 || key == 3 || key == 4 || key == 5 || key == 6 || key == 7 || key == 8 || key == 9) {
            // Shift digits to the left to accommodate new input
            for (int i = 3; i > 0; i--) {
                a[i] = a[i - 1];  // Shift digits
            }
            a[0] = key;  // Set new key at the rightmost position
            Display_7seg(a);  // Update display
        } else if (key == 10) {  // ← (Move digits to the left)
            int temp = a[0];  // Store leftmost digit
            for (int i = 0; i < 3; i++) {
                a[i] = a[i + 1];  // Shift digits to the left
            }
            a[3] = temp;  // Place the leftmost digit at the right
            Display_7seg(a);  // Update display
        } else if (key == 12) {  // → (Move digits to the right)
            int temp = a[3];  // Store rightmost digit
            for (int i = 3; i > 0; i--) {
                a[i] = a[i - 1];  // Shift digits to the right
            }
            a[0] = temp;  // Place the rightmost digit at the left
            Display_7seg(a);  // Update display
        } else if (key == 11) {  // R (Clear display)
            Clear_7seg(a);  // Clear all digits
        }
    }
}
