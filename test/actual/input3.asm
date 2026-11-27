. input3: invalid input - every line below must produce a diagnostic
BAD    START  1000
DUP    LDA    ALPHA
DUP    STA    ALPHA
       FOO    ALPHA
       LDA    MISSING
       STA    ALPHA,Y
       LDA    #5
       CLEAR  Q
       RSUB   ALPHA
       LDA
ALPHA  WORD   16777216
ODD    BYTE   X'ABC'
HEXBAD BYTE   X'GG'
       BYTE   C'OPEN
       BYTE   Z'AB'
       RESW   -2
       RESB   abc
       RESW   20000
       END    NOWHERE
