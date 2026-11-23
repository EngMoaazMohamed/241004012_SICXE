DEMO   START  1000
FIRST  LDA    ALPHA
       ADD    ONE
       STA    ALPHA
       LDCH   STR,X
       RSUB
ALPHA  RESW   1
ONE    WORD   1
STR    BYTE   C'AB'
       END    FIRST
