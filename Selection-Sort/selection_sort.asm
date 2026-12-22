include \masm32\include\masm32rt.inc
.686

.data
    array_size  DD  8
    array       DD  5, 3, 8, 4, 2, 7, 1, 6
    msgSorted   BYTE "Sorted Array: ", 0

.code
Sort PROC
    mov ECX, array_size
    dec ECX
    xor ESI, ESI
  sort:   
    cmp ESI, array_size
    jge done
    mov EAX, array[ESI*4]
    mov EDX, ESI

    mov ECX, EAX
    mov EDI, ESI
    inc EDI
    mov EDX, ESI
  find_min:
    cmp EDI, array_size
    jge exchange
    mov EAX, array[EDI*4]
    cmp EAX, ECX
    jge new_min
    mov ECX, array[EDI*4]
    mov EDX, EDI
  new_min:
    inc EDI
    jmp find_min             
  exchange:
    mov EAX, array[ESI*4]
    mov array[EDX*4], EAX
    mov array[ESI*4], ECX
    inc ESI
    jmp sort       
  done:
    ret
Sort ENDP

start:   
    xor   esi, esi
    printf("Original Array:\n")
    REPEAT 8
        printf("%d\t", array[esi])
        add   esi, 4 
    ENDM
    printf("\n")

    call Sort

    xor   esi, esi
    printf("%s", addr msgSorted)
    REPEAT 8
        printf("%d\t", array[esi])
        add   esi, 4 
    ENDM
    printf("\n")
    inkey
    exit
end start
