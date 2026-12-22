.MODEL SMALL
.STACK 100H

.DATA
Aplus_GPA       db 4              ; Integer part of GPA value for A+
                db '.'            ; Decimal point
                db '3'            ; Decimal part of GPA value for A+
A_GPA           db 4              ; GPA value for A
Aminus_GPA      db 3              ; Integer part of GPA value for A-
                db '.'            ; Decimal point
                db '7'            ; Decimal part of GPA value for A-
Bplus_GPA       db 3              ; Integer part of GPA value for B+
                db '.'            ; Decimal point
                db '3'            ; Decimal part of GPA value for B+
B_GPA           db 3              ; GPA value for B
Bminus_GPA      db 2              ; Integer part of GPA value for B-
                db '.'            ; Decimal point
                db '7'            ; Decimal part of GPA value for B-
Cplus_GPA       db 2              ; Integer part of GPA value for C+
                db '.'            ; Decimal point
                db '3'            ; Decimal part of GPA value for C+
C_GPA           db 2              ; GPA value for C
Cminus_GPA      db 1              ; Integer part of GPA value for C-
                db '.'            ; Decimal point
                db '7'            ; Decimal part of GPA value for C-
Dplus_GPA       db 1              ; Integer part of GPA value for D+
                db '.'            ; Decimal point
                db '3'            ; Decimal part of GPA value for D+
D_GPA           db 1              ; GPA value for D
Dminus_GPA      db 0              ; Integer part of GPA value for D-
                db '.'            ; Decimal point
                db '7'            ; Decimal part of GPA value for D-
F_GPA           db 0              ; GPA value for F

greeting        db "Please enter your grades: $"
greetingLength  dd 25
input           db ?
newline         db 13, 10, '$'         ; ASCII for carriage return and line feed
error_msg       db "ERROR", 13, 10, '$'   ; Include two newline characters after ERROR
count           db 0                    ; Variable to store the count of grades entered
total           db 0                    ; Variable to store the total GPA sum
output_msg      db "Your GPA is: ", 13, 10, '$'  ; Define output_msg before referencing it
count_msg       db "Number of course(s): ", 13, 10, '$'  ; Define count_msg before referencing it

.CODE
MAIN PROC
    MOV AX, @DATA
    MOV DS, AX
    
    MOV AH, 09h            ; Display prompt
    MOV DX, OFFSET greeting
    INT 21H

read_loop:
    MOV AH, 01h            ; Read a single character
    INT 21H
    CMP AL, 13             ; Check if Enter key is pressed
    JE display_newline     ; If Enter, display newline
    CMP AL, '0'            ; Check if '0' to exit
    JE calculate_average   ; If '0', calculate average and exit program
    
    ; Check for valid grades from A+ to D-
    CMP AL, 'A'            ; Check if input is 'A'
    JE add_A_GPA
    CMP AL, 'B'            ; Check if input is 'B'
    JE add_B_GPA
    CMP AL, 'C'            ; Check if input is 'C'
    JE add_C_GPA
    CMP AL, 'D'            ; Check if input is 'D'
    JE add_D_GPA
    CMP AL, 'F'            ; Check if input is 'F'
    JE add_F_GPA
    
    ; If input is not valid, display error message
    MOV AH, 09h
    MOV DX, OFFSET newline  ; Display newline
    INT 21H
    MOV DX, OFFSET error_msg ; Display error message
    INT 21H
    JMP read_loop

add_A_GPA: 
    MOV AH, 01h            ; Read the next character to check for +/-
    INT 21H
    CMP AL, '+'            ; Check if A+
    JE add_Aplus_GPA
    CMP AL, '-'            ; Check if A-
    JE add_Aminus_GPA
    ; If not + or -, treat it as A
    mov al, A_GPA
    add total, al
    inc count
    jmp read_loop

add_B_GPA:
    MOV AH, 01h            ; Read the next character to check for +/-
    INT 21H
    CMP AL, '+'            ; Check if B+
    JE add_Bplus_GPA
    CMP AL, '-'            ; Check if B-
    JE add_Bminus_GPA
    ; If not + or -, treat it as B
    mov al, B_GPA
    add total, al
    inc count  
    jmp read_loop

add_C_GPA:
    MOV AH, 01h            ; Read the next character to check for +/-
    INT 21H
    CMP AL, '+'            ; Check if C+
    JE add_Cplus_GPA
    CMP AL, '-'            ; Check if C-
    JE add_Cminus_GPA
    ; If not + or -, treat it as C
    mov al, C_GPA
    add total, al
    inc count
    jmp read_loop

add_D_GPA: 
    MOV AH, 01h            ; Read the next character to check for +/-
    INT 21H
    CMP AL, '+'            ; Check if D+
    JE add_Dplus_GPA
    CMP AL, '-'            ; Check if D-
    JE add_Dminus_GPA
    ; If not + or -, treat it as D
    mov al, D_GPA
    add total, al
    inc count
    jmp read_loop

add_F_GPA:
    ; F grade
    mov al, F_GPA 
    add total, al
    inc count
    jmp read_loop

add_Aplus_GPA:
    ; A+ grade
    mov al, Aplus_GPA
    add total, al
    inc count
    jmp read_loop

add_Aminus_GPA:
    ; A- grade
    mov al, Aminus_GPA
    add total, al
    inc count
    jmp read_loop

add_Bplus_GPA:
    ; B+ grade
    mov al, Bplus_GPA
    add total, al
    inc count
    jmp read_loop

add_Bminus_GPA:
    ; B- grade
    mov al, Bminus_GPA
    add total, al
    inc count
    jmp read_loop

add_Cplus_GPA:
    ; C+ grade
    mov al, Cplus_GPA
    add total, al
    inc count
    jmp read_loop

add_Cminus_GPA:
    ; C- grade
    mov al, Cminus_GPA
    add total, al
    inc count
    jmp read_loop

add_Dplus_GPA:
    ; D+ grade
    mov al, Dplus_GPA
    add total, al
    inc count
    jmp read_loop

add_Dminus_GPA:
    ; D- grade
    mov al, Dminus_GPA
    add total, al
    inc count
    jmp read_loop

display_newline:
    ; Display newline
    MOV AH, 09h
    MOV DX, OFFSET newline
    INT 21H
    JMP read_loop

; Calculate average GPA
calculate_average:
    ; Calculate total GPA in floating-point representation
    MOV AH, 00h              ; Clear AH
    MOV AL, total            ; Move total into AL
    XOR DX, DX               ; Clear DX
    DIV count                 ; Divide total by count to get average

    ; Convert total GPA to floating-point representation
    MOV BL, 10               ; Base for division
    MOV CX, 2                ; Number of digits for decimal part
    XOR AX, AX               ; Clear AX
    MOV BX, 0                 ; Clear BX for storing decimal part
    MOV DL, 10               ; Precision for decimal part
    DIV BL                   ; Divide total by 10
    MOV AH, AL               ; Move quotient to AH
    XOR AL, AL               ; Clear AL
    DIV DL                   ; Divide total by 10 to get decimal part
    MOV BL, AL               ; Move remainder to BL

    ; Display "Your GPA is: " message
    MOV AH, 09h
    MOV DX, OFFSET output_msg
    INT 21H

    ; Convert integer part to ASCII and display
    ADD AH, '0'              ; Convert result to ASCII
    MOV DL, AH               ; Move ASCII character to DL
    MOV AH, 02h              ; Function to display character
    INT 21H

    ; Display decimal point
    MOV DL, '.'              ; Decimal point
    MOV AH, 02h              ; Function to display character
    INT 21H

    ; Convert decimal part to ASCII and display
    ADD BL, '0'              ; Convert result to ASCII
    MOV DL, BL               ; Move ASCII character to DL
    MOV AH, 02h              ; Function to display character
    INT 21H

    ; Display newline
    MOV AH, 09h
    MOV DX, OFFSET newline
    INT 21H

    ; Display "Number of course(s): " message
    MOV DX, OFFSET count_msg
    INT 21H

    ; Convert count to ASCII and display
    MOV AH, 00h              ; Clear AH
    MOV AL, count            ; Move count into AL
    XOR DX, DX               ; Clear DX
    MOV CX, 10               ; Set CX to 10 for division
divide_loop:
    DIV CX                   ; Divide count by 10
    ADD DL, '0'              ; Convert remainder to ASCII
    PUSH DX                  ; Push remainder onto stack
    OR AL, AL                ; Check if quotient is zero
    JNZ divide_loop          ; If not zero, continue dividing
display_loop:
    POP DX                   ; Pop remainder from stack
    MOV AH, 02h              ; Function to display character
    INT 21H
    DEC SI                   ; Decrement SI
    JNZ display_loop         ; Continue until all digits are displayed

    ; Display newline
    MOV AH, 09h
    MOV DX, OFFSET newline
    INT 21H

    JMP exit_prog


exit_prog:
    MOV AH, 4CH            ; Terminate the program
    INT 21H

MAIN ENDP

END MAIN
