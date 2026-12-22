#include <stdio.h>
#include "NUC100Series.h"
#include "MCU_init.h"
#include "SYS_init.h"
#include "Seven_Segment.h"
#include "Scankey.h"

// Function to display digits on 7-segment LEDs
void Display_7seg(int value[4])
{
    // Loop through the four digits
    for (int i = 0; i < 4; i++) {
        CloseSevenSegment();               // Clear the segment display
        ShowSevenSegment(3 - i, value[i]); // Display the correct digit on the corresponding segment
        CLK_SysTickDelay(50000);            // Delay for visibility
    }
}


int main(void)
{
    int a[4] = {0, 0, 0, 0}; // Array to store the four digits
    int click = 1; // Keeps track of when a key is pressed
    int key = 0, lastKey = 0;

    SYS_Init(); // System initialization

    OpenSevenSegment(); // Initialize the 7-segment display
    OpenKeyPad();       // Initialize the keypad

    while (1) {
        key = ScanKey(); // Read the current key pressed
        
        // When no key is pressed, key will be 0
        if (key == 0) {
            click = 1; // Reset click to allow for the next key press
        } else {
            // When a valid key is pressed
            if (click == 1 && key != lastKey) { // Ensures the key is only registered once
                // Shift digits left
                a[3] = a[2];
                a[2] = a[1];
                a[1] = a[0];
                a[0] = key; // Set the new key to the rightmost position

                Display_7seg(a); // Update the 7-segment display

                click = 0; // Reset click to avoid continuous input
                lastKey = key; // Store the last key pressed
            }
        }
    }
}
