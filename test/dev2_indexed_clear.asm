. indexed operands, CLEAR, spaced ",X", lowercase mnemonic
T2     START  0
       CLEAR  X
       clear  PC
       LDX    ZERO
LOOP   STCH   BUF,X
       STCH   BUF, X
       TIX    LEN
       JLT    LOOP
       RSUB   . comment after RSUB
ZERO   WORD   0
LEN    WORD   3
BUF    RESB   3
       END
