"""Two-pass SIC assembler (standard SIC format + CLEAR). Standard library only."""
import re

MAX_ADDR = 0x7FFF
MEM_END = 0x8000          # first address outside SIC memory
MAX_TEXT = 30             # max bytes per T record

OPTAB = {
    'ADD': 0x18, 'AND': 0x40, 'COMP': 0x28, 'DIV': 0x24, 'J': 0x3C, 'JEQ': 0x30,
    'JGT': 0x34, 'JLT': 0x38, 'JSUB': 0x48, 'MUL': 0x20, 'OR': 0x44, 'SUB': 0x1C,
    'LDA': 0x00, 'LDB': 0x68, 'LDCH': 0x50, 'LDL': 0x08, 'LDS': 0x6C, 'LDT': 0x74,
    'LDX': 0x04, 'STA': 0x0C, 'STB': 0x78, 'STCH': 0x54, 'STL': 0x14, 'STS': 0x7C,
    'STSW': 0xE8, 'STT': 0x84, 'STX': 0x10, 'RD': 0xD8, 'TD': 0xE0, 'TIX': 0x2C,
    'WD': 0xDC, 'RSUB': 0x4C, 'CLEAR': 0xB4,
}
REGISTERS = {'A': 0, 'X': 1, 'L': 2, 'B': 3, 'S': 4, 'T': 5, 'F': 6, 'PC': 8, 'SW': 9}
LABEL_RE = re.compile(r'[A-Za-z][A-Za-z0-9_]*$')


class AsmError(Exception):
    pass


class Stmt:
    def __init__(self, line_no, raw, label, op, operand):
        self.line_no, self.raw = line_no, raw
        self.label, self.op, self.operand = label, op, operand
        self.addr = 0
        self.length = 0
        self.bad = False


# ---------------------------------------------------------------- parsing
def parse_line(line_no, raw):
    """Return Stmt, or None for blank/comment lines. Raises AsmError."""
    line = raw.rstrip('\r\n')
    if not line.strip() or line.lstrip().startswith('.'):
        return None
    n = len(line)

    def skip(i):
        while i < n and line[i].isspace():
            i += 1
        return i

    def token(i):
        start, in_q = i, False
        while i < n and (in_q or not line[i].isspace()):
            if line[i] == "'":
                in_q = not in_q
            i += 1
        if in_q:
            raise AsmError("unterminated quoted constant")
        return line[start:i], i

    i, label = 0, None
    if not line[0].isspace():
        label, i = token(0)
    i = skip(i)
    if i >= n or line[i] == '.':
        raise AsmError("missing operation")
    op, i = token(i)
    operand = None
    i = skip(i)
    if i < n and line[i] != '.':
        operand, i = token(i)
        j = skip(i)
        if j < n and line[j] != '.':          # allow "BUF, X" / "BUF ,X"
            nxt, _ = token(j)
            if operand.endswith(',') or nxt.startswith(','):
                operand += nxt
    return Stmt(line_no, raw, label, op.upper(), operand)


def parse_byte(operand):
    """Return bytes for a BYTE operand, else raise AsmError."""
    if not operand:
        raise AsmError("BYTE requires an operand")
    m = re.fullmatch(r"([CcXx])'(.*)'", operand)
    if not m:
        raise AsmError(f"malformed BYTE constant {operand}")
    kind, body = m.group(1).upper(), m.group(2)
    if not body:
        raise AsmError("empty BYTE constant")
    if kind == 'C':
        if any(ord(c) > 127 for c in body):
            raise AsmError("non-ASCII character in C constant")
        return body.encode('ascii')
    if not re.fullmatch(r'[0-9A-Fa-f]+', body):
        raise AsmError("non-hex digit in X constant")
    if len(body) % 2:
        raise AsmError("X constant has an odd number of hex digits")
    return bytes.fromhex(body)


def parse_int(text, what):
    if not text or not re.fullmatch(r'[+-]?\d+', text):
        raise AsmError(f"{what} requires a decimal integer operand")
    return int(text)


def parse_word(operand):
    v = parse_int(operand, "WORD")
    if not -(1 << 23) <= v <= (1 << 24) - 1:
        raise AsmError(f"WORD value {v} does not fit in 3 bytes")
    return v & 0xFFFFFF


# ---------------------------------------------------------------- pass 1
def pass1(lines, diags, warnings):
    stmts, symtab = [], {}
    locctr = start = 0
    name = ''
    first = True
    ended = overflowed = False

    for no, raw in enumerate(lines, 1):
        try:
            st = parse_line(no, raw)
        except AsmError as e:
            diags.append((no, str(e)))
            first = False
            continue
        if st is None:
            continue
        if ended:
            warnings.append((no, "statement after END ignored"))
            continue
        is_first, first = first, False

        if st.op == 'START':
            if not is_first:
                diags.append((no, "START must be the first statement"))
                continue
            if st.label:
                name = st.label
                if len(name) > 6:
                    diags.append((no, "program name longer than 6 characters"))
            if st.operand:
                if not re.fullmatch(r'[0-9A-Fa-f]+', st.operand):
                    diags.append((no, f"START operand {st.operand} is not hexadecimal"))
                else:
                    locctr = start = int(st.operand, 16)
                    if start > MAX_ADDR:
                        diags.append((no, "START address exceeds 7FFF"))
            if st.label and LABEL_RE.match(st.label):
                symtab[st.label] = locctr      # program name is a valid symbol
            st.addr = locctr
            stmts.append(st)
            continue

        if st.label:
            if not LABEL_RE.match(st.label):
                diags.append((no, f"invalid label '{st.label}'"))
            elif st.label in symtab:
                diags.append((no, f"duplicate label '{st.label}'"))
            else:
                symtab[st.label] = locctr

        st.addr = locctr
        try:
            if st.op in OPTAB:
                st.length = 2 if st.op == 'CLEAR' else 3
            elif st.op == 'WORD':
                parse_word(st.operand)
                st.length = 3
            elif st.op == 'BYTE':
                st.length = len(parse_byte(st.operand))
            elif st.op in ('RESB', 'RESW'):
                cnt = parse_int(st.operand, st.op)
                if cnt < 0:
                    raise AsmError(f"{st.op} count must not be negative")
                st.length = cnt * (3 if st.op == 'RESW' else 1)
            elif st.op == 'END':
                stmts.append(st)
                ended = True
                continue
            elif st.op == 'START':
                raise AsmError("duplicate START")
            else:
                raise AsmError(f"invalid operation '{st.op}'")
        except AsmError as e:
            diags.append((no, str(e)))
            st.bad = True
            stmts.append(st)
            continue

        locctr += st.length
        if locctr > MEM_END:
            if not overflowed:
                diags.append((no, "address overflow: program exceeds 7FFF"))
                overflowed = True
            st.bad = True
        stmts.append(st)

    if not ended:
        diags.append((len(lines), "missing END statement"))
    return stmts, symtab, name, start, locctr - start


# ---------------------------------------------------------------- pass 2
def encode_instruction(st, symtab):
    op = st.op
    if op == 'RSUB':
        if st.operand:
            raise AsmError("RSUB takes no operand")
        return '4C0000'
    if op == 'CLEAR':
        if not st.operand:
            raise AsmError("CLEAR requires a register operand")
        reg = st.operand.upper()
        if reg not in REGISTERS:
            raise AsmError(f"invalid register '{st.operand}'")
        return f'B4{REGISTERS[reg]:X}0'
    if not st.operand:
        raise AsmError(f"{op} requires an operand")
    operand, indexed = st.operand, False
    if ',' in operand:
        sym, _, idx = operand.partition(',')
        if not sym or idx.strip().upper() != 'X':
            raise AsmError(f"invalid operand '{operand}' (only ,X indexing is supported)")
        operand, indexed = sym.strip(), True
    if operand[0] in '#@=':
        raise AsmError(f"SIC/XE addressing '{operand[0]}' is not supported")
    if operand not in symtab:
        raise AsmError(f"undefined symbol '{operand}'")
    addr = symtab[operand]
    if addr > MAX_ADDR:
        raise AsmError(f"address {addr:X} does not fit in 15 bits")
    return f'{OPTAB[op]:02X}{addr | (0x8000 if indexed else 0):04X}'


class TextBuilder:
    def __init__(self):
        self.records, self.groups, self.start, self.size = [], [], 0, 0

    def flush(self):
        if self.groups:
            self.records.append(f"T^{self.start:06X}^{self.size:02X}^" + '^'.join(self.groups))
        self.groups, self.size = [], 0

    def add(self, addr, hexcode):
        nbytes = len(hexcode) // 2
        if nbytes > MAX_TEXT:                    # long BYTE: split into chunks
            self.flush()
            for k in range(0, len(hexcode), MAX_TEXT * 2):
                self.add(addr + k // 2, hexcode[k:k + MAX_TEXT * 2])
            return
        if self.groups and (addr != self.start + self.size or self.size + nbytes > MAX_TEXT):
            self.flush()
        if not self.groups:
            self.start = addr
        self.groups.append(hexcode)
        self.size += nbytes


def pass2(stmts, symtab, name, start, length, diags):
    tb = TextBuilder()
    first_instr = None
    end_stmt = None
    for st in stmts:
        if st.op == 'START':
            continue
        if st.op == 'END':
            end_stmt = st
            continue
        if st.bad:
            continue
        try:
            if st.op in OPTAB:
                if first_instr is None:
                    first_instr = st.addr
                tb.add(st.addr, encode_instruction(st, symtab))
            elif st.op == 'WORD':
                tb.add(st.addr, f'{parse_word(st.operand):06X}')
            elif st.op == 'BYTE':
                tb.add(st.addr, parse_byte(st.operand).hex().upper())
            elif st.length > 0:                  # RESB / RESW leave a gap
                tb.flush()
        except AsmError as e:
            diags.append((st.line_no, str(e)))
    tb.flush()

    entry = None
    if end_stmt is not None:
        if end_stmt.operand:
            if end_stmt.operand in symtab:
                entry = symtab[end_stmt.operand]
            else:
                diags.append((end_stmt.line_no, f"undefined symbol '{end_stmt.operand}' in END"))
        else:
            entry = first_instr if first_instr is not None else start
    header = f"H^{name:<6}^{start:06X}^{length:06X}"
    return [header] + tb.records + ([f"E^{entry:06X}"] if entry is not None else [])


def assemble(source_text):
    """Return (object_records or None, diagnostics, warnings)."""
    diags, warnings = [], []
    stmts, symtab, name, start, length = pass1(source_text.splitlines(), diags, warnings)
    records = pass2(stmts, symtab, name, start, length, diags)
    diags.sort(key=lambda d: d[0])
    return (None if diags else records), diags, warnings
