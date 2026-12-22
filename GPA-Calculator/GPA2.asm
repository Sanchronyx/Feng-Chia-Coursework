ST       START    0

FIRST	 LDA ZERO         . Load accumulator with zero
         STA INDEX        . Store zero in INDEX (index counter)

ADDLP    LDX GRADE        . Load index register with GRADE
         LDA RESET        . Load accumulator with RESET (zero)
         STA GRADE        . Store RESET in GRADE (current grade)
	 LDA MATH
	 STA MATH
	 LDB CH
	 STB CH
	 LDF EN
	 STF EN
	 LDL BIO
	 STL BIO
	 LDS HIST
	 STS HIST
	 JSUB GRADE
         
COMPA    COMPR  A,	  . Compare current grade with A
         JEQ   ADDA       . Jump to ADDA if current grade is A
         COMPR  B,        . Compare current grade with B
         JEQ   ADDB      . Jump to ADDB if current grade is B
         COMPR  F,        . Compare current grade with C
         JEQ   ADDC     . Jump to ADDC if current grade is C
         COMPR  L,       . Compare current grade with D
         JEQ   ADDD       . Jump to ADDD if current grade is D
         COMPR  S,       . Compare current grade with F
         JEQ   ADDE      . Jump to ADDF if current grade is F

ADDLOOP  ADD GRADE        . Add current grade to GRADE
         STA Gst       . Store the sum in GRADESTORAGE
         LDA COUNT
         ADD COUNT  1
                          . Jump back to ADDLP

ADDA     LDA MATH         . Load accumulator with value of math(4)
         J             . Jump to ADD

ADDB     LDB CH           . Load accumulator with value of chinese (3)
         J           . Jump to ADD

ADDC     LDF EN           . Load accumulator with value of english (2)
         J            . Jump to ADD

ADDD     LDL BIO          . Load accumulator with value of bio (1)
         J            . Jump to ADD

ADDE    LDS HIST          . Load accumulator with value of history (0)
         J            . Jump to ADD
	 END	FIRST
                          . Define exit instruction
RESET    RESW 0           . Define RESET constant
ZERO     RESW 0
MATH     RESW 4           . Define constant for grade math
CH       RESW 3           . Define constant for grade chinese
EN       RESW 2           . Define constant for grade english
BIO      RESW 1           . Define constant for grade bio
HIST     RESW 0           . Define constant for grade history
INDEX    RESW 1           . Reserve space for INDEX (index counter)
GRADE    RESW 1           . Reserve space for GRADE array
COUNT    BYTE 1           . 
GPA      RESW 1           . Reserve space for GPA array
Gst      RESW 1              . Reserve space for GRADESTORAGE array
FGPA     RESW 1           . Reserve space for FINALGPA array
