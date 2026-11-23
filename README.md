# SIC Assembler (ECE3502)

Two-pass SIC assembler, command-line only.

## Language / version
Python 3.8+ (tested 3.12), standard library only.

## Run file
`src/main.py`

```
python src/main.py test/actual/input1.asm -o test/actual/output1.obj
```
Without `-o`, output goes next to the input as `<name>.obj`. Exit code 0 = success, 1 = assembly errors (no object file is written), 2 = unreadable input.

## Run tests
```
python test/run_tests.py
```

## Source format
Free-form: a label starts in column 1; operation and operand are separated by whitespace; a line starting with `.` is a comment; text after the operand is a comment. `,X` may be written `BUF,X` or `BUF, X`. Mnemonics/directives are case-insensitive; symbols are case-sensitive.

## How the passes work
- **Pass 1:** parses each line, checks the operation against OPTAB/directives, builds SYMTAB from labels, advances LOCCTR (3 per instruction, 2 for CLEAR, BYTE length, RESB n, RESW 3n), reports duplicate labels, invalid operations, malformed constants and address overflow past 7FFF. Computes program length.
- **Pass 2:** resolves operands from the completed SYMTAB, encodes opcode + x bit (+8000) + 15-bit address, CLEAR, RSUB, WORD, BYTE, and builds H/T/E records. T records hold up to 30 bytes and are closed on a gap (RESB/RESW) or when the next item would not fit; a BYTE longer than 30 bytes is split.

## Decisions
- WORD accepts -8388608 .. 16777215 (two's complement for negatives).
- RESB/RESW counts must be >= 0 (zero reserves nothing); negative is an error.
- The START label is added to SYMTAB, so `END <program name>` works.
- Statements after END are ignored with a warning.
- Output is only written if there are zero errors.

## Tests
| File | Covers |
|---|---|
| test/dev1_guide_example.asm | guide example (exact expected output from the guide) |
| test/dev2_indexed_clear.asm | ,X forms, CLEAR, RSUB with comment |
| test/dev3_text_split.asm | 30-byte split, gap after RESB, long BYTE |
| test/dev4_odd_hex.asm | malformed X constants |
| test/dev5_start_label_res0.asm | `END` naming the START label, RESB 0 / RESW 0 |
| test/dev6_negative_res.asm | negative RESB/RESW rejected |
| test/actual/input1.asm | full program, all instruction groups, directives |
| test/actual/input2.asm | boundaries: no START, END w/o operand, WORD min/max, memory full to 7FFF |
| test/actual/input3.asm | 17 invalid-input diagnostics |

## Evidence
- Screenshots: [run1](screenshot/run1.png), [run2](screenshot/run2.png), [run3](screenshot/run3.png), [run4](screenshot/run4.png)
- Test outputs: [output1.obj](test/actual/output1.obj), [output2.obj](test/actual/output2.obj), [output3 errors](test/actual/output3_expected_errors.txt)
- Test runner: [test/run_tests.py](test/run_tests.py)
- Key commits: see `git log` (add links to your key commits here)
