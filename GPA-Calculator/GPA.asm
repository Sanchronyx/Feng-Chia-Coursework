START    LDA ZERO         . Load accumulator with zero
         STA INDEX        . Store zero in INDEX (index counter)

ADDLP    LDX GRADE        . Load index register with GRADE
         LDA RESET        . Load accumulator with RESET (zero)
         STA GRADE        . Store RESET in GRADE (current grade)
         STA CREDITS      . Store RESET in CREDITS (total credits)

COMPA    COMPR GRADE, A  . Compare current grade with A
         JEQ ADDA         . Jump to ADDA if current grade is A
         COMPR GRADE, B  . Compare current grade with B
         JEQ ADDB         . Jump to ADDB if current grade is B
         COMPR GRADE, C  . Compare current grade with C
         JEQ ADDC         . Jump to ADDC if current grade is C
         COMPR GRADE, D  . Compare current grade with D
         JEQ ADDD         . Jump to ADDD if current grade is D
         COMPR GRADE, F  . Compare current grade with F
         JEQ ADDF         . Jump to ADDF if current grade is F

ADD      ADD GRADE        . Add current grade to GRADE
         STA GRADESTORAGE . Store the sum in GRADESTORAGE
         LDA COUNTER
         ADD COUNTER, 1
         JUMP ADDLP       . Jump back to ADDLP

ADDA     LDA A            . Load accumulator with value of A (4)
         JUMP ADD         . Jump to ADD

ADDB     LDA B            . Load accumulator with value of B (3)
         JUMP ADD         . Jump to ADD

ADDC     LDA C            . Load accumulator with value of C (2)
         JUMP ADD         . Jump to ADD

ADDD     LDA D            . Load accumulator with value of D (1)
         JUMP ADD         . Jump to ADD

ADDF     LDA F            . Load accumulator with value of F (0)
         JUMP ADD         . Jump to ADD

EXIT     WORD P           . Define exit instruction
RESET    WORD 0           . Define RESET constant
A        WORD 4           . Define constant for grade A
B        WORD 3           . Define constant for grade B
C        WORD 2           . Define constant for grade C
D        WORD 1           . Define constant for grade D
F        WORD 0           . Define constant for grade F
INDEX    WORD 1           . Reserve space for INDEX (index counter)
GRADE    WORD 1         . Reserve space for GRADE array
COUNTER  BYTE 1         . 
GPA      WORD 1         . Reserve space for GPA array
GRADESTORAGE WORD 1     . Reserve space for GRADESTORAGE array
FINALGPA WORD 1         . Reserve space for FINALGPA array
END                       . End of program
