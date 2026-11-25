. 30-byte limit, gap after RESB, long BYTE split
T3     START  2000
       LDA    A1
       STA    A1
       LDA    A1
       STA    A1
       LDA    A1
       STA    A1
       LDA    A1
       STA    A1
       LDA    A1
       STA    A1
       LDA    A1
       STA    A1
A1     WORD   5
GAP    RESB   10
MSG    BYTE   C'THIS IS A LONG MESSAGE OF MORE THAN THIRTY BYTES'
       END
