#!/usr/bin/env python3
"""Hack assembler (two-pass) - Nand to Tetris capstone.

Usage: python assembler.py Prog.asm [Prog.hack]

Extra feature (K = 26, K mod 3 = 2):
    print a warning if the same label is defined more than once.
    The FIRST definition is kept; the warning goes to stderr.
"""
import sys
import os

# ---------- code tables ----------
_COMP_A = {
    "0": "101010", "1": "111111", "-1": "111010",
    "D": "001100", "A": "110000", "!D": "001101", "!A": "110001",
    "-D": "001111", "-A": "110011", "D+1": "011111", "A+1": "110111",
    "D-1": "001110", "A-1": "110010", "D+A": "000010", "D-A": "010011",
    "A-D": "000111", "D&A": "000000", "D|A": "010101",
}
COMP = {}
for _k, _v in _COMP_A.items():
    COMP[_k] = "0" + _v                       # a = 0 (uses A)
    if "A" in _k:
        COMP[_k.replace("A", "M")] = "1" + _v  # a = 1 (uses M)
# commutative spellings
for _a, _b in (("D+A", "A+D"), ("D&A", "A&D"), ("D|A", "A|D"),
               ("D+M", "M+D"), ("D&M", "M&D"), ("D|M", "M|D")):
    COMP[_b] = COMP[_a]

JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}


class AsmError(Exception):
    pass


def dest_bits(d):
    if len(set(d)) != len(d) or any(c not in "ADM" for c in d):
        raise AsmError("invalid destination '%s'" % d)
    return "".join("1" if c in d else "0" for c in "ADM")


def predefined():
    t = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
         "SCREEN": 16384, "KBD": 24576}
    for i in range(16):
        t["R%d" % i] = i
    return t


def clean(line):
    """Remove comments and all whitespace."""
    if "//" in line:
        line = line[:line.index("//")]
    return "".join(line.split())


def first_pass(lines, symbols):
    """Record labels -> ROM address; return list of (lineno, instruction)."""
    program = []
    label_line = {}
    for lineno, raw in enumerate(lines, 1):
        line = clean(raw)
        if not line:
            continue
        if line.startswith("("):
            if not line.endswith(")") or len(line) < 3:
                raise AsmError("Line %d: invalid label '%s'" % (lineno, line))
            name = line[1:-1]
            if name in label_line:
                # --- extra feature for K mod 3 == 2 ---
                print("Warning: Line %d: label '(%s)' already defined on "
                      "line %d; keeping the first definition"
                      % (lineno, name, label_line[name]), file=sys.stderr)
                continue
            label_line[name] = lineno
            symbols[name] = len(program)
        else:
            program.append((lineno, line))
    return program


def translate_c(line):
    dest, comp, jump = "", line, ""
    if "=" in comp:
        dest, comp = comp.split("=", 1)
    if ";" in comp:
        comp, jump = comp.split(";", 1)
    if comp not in COMP:
        raise AsmError("invalid computation '%s'" % comp)
    if jump not in JUMP:
        raise AsmError("invalid jump '%s'" % jump)
    return "111" + COMP[comp] + dest_bits(dest) + JUMP[jump]


def second_pass(program, symbols):
    out = []
    next_var = 16
    for lineno, line in program:
        try:
            if line.startswith("@"):
                sym = line[1:]
                if not sym:
                    raise AsmError("empty A-instruction")
                if sym.isdigit():
                    value = int(sym)
                else:
                    if sym[0].isdigit():
                        raise AsmError("invalid symbol '%s'" % sym)
                    if sym not in symbols:
                        symbols[sym] = next_var   # new variable
                        next_var += 1
                    value = symbols[sym]
                if value > 32767:
                    raise AsmError("address %d out of range" % value)
                out.append(format(value, "016b"))
            else:
                out.append(translate_c(line))
        except AsmError as e:
            raise AsmError("Line %d: %s" % (lineno, e))
    return out


def assemble(lines):
    symbols = predefined()
    program = first_pass(lines, symbols)
    return second_pass(program, symbols)


def main():
    if len(sys.argv) < 2:
        print("Usage: python assembler.py Prog.asm [Prog.hack]")
        sys.exit(1)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".hack"
    with open(src) as f:
        lines = f.read().splitlines()
    try:
        code = assemble(lines)
    except AsmError as e:
        print("Error:", e, file=sys.stderr)
        sys.exit(1)
    with open(dst, "w") as f:
        f.write("\n".join(code) + "\n")
    print("Wrote %d instructions to %s" % (len(code), dst))


if __name__ == "__main__":
    main()
