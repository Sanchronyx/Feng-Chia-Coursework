SUM     START   4000          // Program starts at address 4000
FIRST   LDX     ZERO          // Initialize index register X to 0
        LDA     ZERO          // Initialize accumulator A to 0
LOOP    ADD     TABLE, X      // Add the value at TABLE + X to accumulator A
        TIX     COUNT         // Increment index register X and compare with COUNT
        JLT     LOOP          // If X < COUNT, jump to LOOP
        STA     total         // Store the result in total
        RSUB                  // Return from subroutine
TABLE   WORD    1, 2, 3, 4, 5 // Example values for TABLE
COUNT   WORD    5             // Number of elements in TABLE
ZERO    WORD    0             // Constant zero
total   RESW    1             // Reserve one word for total
        END     FIRST         // End of program