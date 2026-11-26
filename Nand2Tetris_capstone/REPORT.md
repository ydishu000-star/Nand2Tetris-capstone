# Capstone Project: Make the Computer Draw a Box

**Name:** Dishu yadav  **Roll No.:** 2501730126  
**Personal number K = 26**  
Course: Nand to Tetris – I, School of Engineering & Technology, K.R. Mangalam University

## 1. Derived values for K = 26
| Item | Calculation | Result |
|---|---|---|
| Extra assembler feature | 26 mod 3 = 2 | Warn on duplicate label |
| Starting row | K | 26 |
| Height | fixed | 20 rows (rows 26–45) |
| Width | 16 × ((26 mod 4) + 1) = 16 × 3 | 48 pixels = 3 words per row |
| First word address | SCREEN + 32 × 26 = 16384 + 832 | 17216 |
| Last row start address | 17216 + 32 × 19 | 17824 |

## 2. Hack computer (Part A)
- **CPU.hdl**: bit 15 selects A- or C-instruction. The A register loads from the instruction (A-instr) or the ALU output (dest bit A). The ALU's y input is A or M, chosen by the a-bit (bit 12). D loads when dest bit D is set. `writeM` = C-instruction AND dest bit M. Jump = (j1 AND ng) OR (j2 AND zr) OR (j3 AND positive), where positive = NOT zr AND NOT ng, and it only applies to C-instructions. The PC is fed from A.
- **Memory.hdl**: address bit 14 chooses RAM16K (0) or the I/O half (1). In the I/O half, address bit 13 chooses Screen (0) or Keyboard (1). The load signal is routed with two DMux chips and the output with two Mux16 chips.
- **Computer.hdl**: ROM32K (instruction fetch) + CPU + Memory, wired in a loop.
- Built-in chips used: *(state here which chips, if any, you replaced with built-ins)*

**Screenshots of official tests:** CPU.tst, Memory.tst, ComputerAdd/Max/Rect.tst — *(insert)*

## 3. Two-pass assembler (Part B)
- **Pass 1:** strips comments, whitespace and blank lines. Each `(LABEL)` is recorded in the symbol table with the address of the next real instruction; labels do not produce code.
- **Pass 2:** `@number` becomes a 15-bit value with a leading 0. `@symbol` is looked up; an unknown symbol is a new variable and gets RAM addresses 16, 17, 18, …. C-instructions become `111 a cccccc ddd jjj` using the comp, dest and jump tables.
- Predefined symbols: R0–R15, SP, LCL, ARG, THIS, THAT, SCREEN, KBD.
- **Extra feature (K mod 3 = 2):** if a label is defined twice, a warning with both line numbers is printed and the first definition is kept. Evidence: run `python assembler.py dup_label_test.asm` (output in `dup_label_evidence.txt`).
- Tests: Add.asm, Max.asm, Rect.asm, Pong.asm compared with the official assembler — *(insert results)*

## 4. Box program (Part C)
`Box.asm` loops forever. It reads KBD: non-zero sets `color = -1`, zero sets `color = 0`. It then writes `color` into 3 words of each of 20 rows, starting at 17216 and adding 32 after each row. Variables: `color` = RAM[16], `addr` = RAM[17], `rows` = RAM[18]. Pressing a key draws black; releasing it writes 0 and erases the box.

**Screenshot of the box in the CPU Emulator:** *(insert)*

## 5. One mistake and fix
*Initially, I made a mistake in calculating the starting screen memory address. I used an incorrect address, which caused the box to appear at the wrong position on the screen.

*Fix:* I corrected the starting address using the formula SCREEN + (32 × K). Since K = 26, the correct starting address is 16384 + (32 × 26) = 17216. After correcting the address, the box appeared at the intended row.
*
