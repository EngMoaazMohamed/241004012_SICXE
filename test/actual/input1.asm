. input1: normal assembly - every instruction group, indexed, CLEAR, RSUB,
. BYTE (C and X), WORD, RESB, RESW, gap handling, 30-byte split, END label
COPY   START  1000
FIRST  STL    RETADR
       CLEAR  X
       CLEAR  A
       LDX    ZERO
CLOOP  JSUB   RDREC
       LDA    LENGTH
       COMP   ZERO
       JEQ    ENDFIL
       JSUB   WRREC
       J      CLOOP
ENDFIL LDA    EOF
       STA    BUFFER
       LDA    THREE
       STA    LENGTH
       JSUB   WRREC
       LDL    RETADR
       RSUB
EOF     BYTE   C'EOF'
THREE  WORD   3
ZERO   WORD   0
RETADR RESW   1
LENGTH RESW   1
BUFFER RESB   4096
INPUT  BYTE   X'F1'
OUTPUT BYTE   X'05'
RDREC  CLEAR  X
       CLEAR  A
       CLEAR  S
       LDT    MAXLEN
RLOOP  TD     INPUT
       JEQ    RLOOP
       RD     INPUT
       COMP   ZERO
       JEQ    EXIT
       STCH   BUFFER,X
       TIX    MAXLEN
       JLT    RLOOP
EXIT   STX    LENGTH
       RSUB
MAXLEN WORD   4096
WRREC  CLEAR  X
       LDT    LENGTH
WLOOP  TD     OUTPUT
       JEQ    WLOOP
       LDCH   BUFFER,X
       WD     OUTPUT
       TIX    LENGTH
       JLT    WLOOP
       RSUB
       END    FIRST
