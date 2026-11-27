. input2: boundary cases - START omitted (origin 0), END without operand
. (entry = first instruction), WORD min/max, program filling memory up to
. 7FFF exactly, indexed operand at the top of memory (x bit added)
       LDA    TOP
       STA    TOP,X
       CLEAR  T
       LDCH   LAST,X
TOP    WORD   -8388608
MAXW   WORD   16777215
       RESB   32746
LAST   BYTE   C'ENDED'
       END
