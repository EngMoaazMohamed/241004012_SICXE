# SIC Assembler (ECE3502)

Two-pass SIC assembler, command-line only.

## Language / version

Python 3.8+ (tested with Python 3.12), using only the standard library.

## Run file

[`src/main.py`](src/main.py)

```text
python3 src/main.py test/actual/input1.asm -o test/actual/output1.obj
```

Without `-o`, the output is written next to the input as `<name>.obj`.

Exit codes:

- `0` - successful assembly
- `1` - assembly errors; no object file is written
- `2` - unreadable input file

## Run tests

```text
python3 test/run_tests.py
```

## Source format

The assembler uses free-form source lines:

- A label starts in column 1.
- The operation and operand are separated by whitespace.
- A line beginning with `.` is a comment.
- Text after the operand is treated as a comment.
- Indexed operands may be written as `BUF,X` or `BUF, X`.
- Mnemonics and directives are case-insensitive.
- Symbols are case-sensitive.

## How the passes work

- **Pass 1:** Parses each line, validates operations against OPTAB and directives, builds SYMTAB from labels, advances LOCCTR, reports duplicate labels and invalid operations, validates constants, checks address overflow, and computes program length.

- **Pass 2:** Resolves forward references using the completed SYMTAB, encodes instructions and initialized data, handles indexed operands, `CLEAR`, and `RSUB`, and generates H/T/E object records. Text records contain at most 30 contiguous bytes and are split at memory gaps or when the next item would exceed 30 bytes. Long `BYTE` constants are split across text records.

## Decisions

- `WORD` accepts values from `-8388608` through `16777215`, using two's-complement encoding for negative values.
- `RESB` and `RESW` accept counts greater than or equal to zero. A zero count reserves no space; negative counts are errors.
- The label on `START` is added to SYMTAB, so `END <program name>` works.
- Statements after `END` are ignored with a warning.
- Output is written only when there are zero assembly errors.

## Tests

| File | Covers |
|---|---|
| `test/dev1_guide_example.asm` | Guide example and expected object output |
| `test/dev2_indexed_clear.asm` | Indexed operands, `CLEAR`, and `RSUB` with comments |
| `test/dev3_text_split.asm` | 30-byte text-record limit, memory gaps, and long `BYTE` values |
| `test/dev4_odd_hex.asm` | Malformed hexadecimal constants |
| `test/dev5_start_label_res0.asm` | `END` naming the `START` label, `RESB 0`, and `RESW 0` |
| `test/dev6_negative_res.asm` | Rejection of negative `RESB` and `RESW` counts |
| `test/actual/input1.asm` | Full successful program covering instructions and directives |
| `test/actual/input2.asm` | Boundary cases, omitted `START`, omitted `END` operand, minimum and maximum words |
| `test/actual/input3.asm` | Invalid-input diagnostics |

## Evidence

- Screenshots: [run1](screenshot/run1.png), [run2](screenshot/run2.png), [run3](screenshot/run3.png), [run4](screenshot/run4.png)
- Test outputs: [output1.obj](test/actual/output1.obj), [output2.obj](test/actual/output2.obj), [expected errors](test/actual/output3_expected_errors.txt)
- Test runner: [test/run_tests.py](test/run_tests.py)

## Key commits

- [Repository setup](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/63a7eca)
- [Assembler core](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/781a6da)
- [Indexed and CLEAR tests](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/64f0ba4)
- [Text-record splitting test](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/eae8929)
- [Malformed constant error test](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/7a17f98)
- [Final samples and regression tests](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/91f906b)
- [CLI screenshots and documentation](https://github.com/EngMoaazMohamed/241004012_SICXE/commit/6ff447a)
