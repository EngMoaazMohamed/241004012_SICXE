. END uses the START label; zero-size reservations
COPY   START  1000
       LDA    VAL
       RESB   0
       RESW   0
VAL    WORD   7
       END    COPY
