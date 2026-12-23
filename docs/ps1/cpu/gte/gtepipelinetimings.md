#   GTE Pipeline Timings
[Overview](#overview)<br/>
[Methodology](#methodology)<br/>
[Result tables](#result-tables)<br/>
[Patterns](#patterns)<br/>
[Caveats and methodology limits](#caveats-and-methodology-limits)<br/>



##   Overview
Each GTE instruction has a documented total cycle count, but games have
historically treated the period between issuing a `cop2 imm25` opcode and
its completion as opaque - the SDK and most documentation only say "do not
modify input registers while a GTE instruction is in flight". In practice
the GTE reads each input register at fixed times within that execution
window, some of them close to its end. After the last read, the register
is safe to overwrite.

This page documents, for each (instruction, input register), the smallest
number `N` of instructions that must be between the GTE command and an
`MTC2`/`CTC2` to that register:
```
  cop2 command
  ...              ; at least N instructions
  mtc2 / ctc2      ; new value for the next command
```
With at least `N` instructions in between, the write changes no result of the
command, and the new value stays in the register. With fewer, the result can be
wrong, or the new value can be lost. `N=0` means that the write can directly
follow the command. The delay of the write itself is already part of `N`.

`N` is counted in instructions of one cycle that run from the instruction cache.
`MTC2` and `CTC2` to other registers take one cycle each while the command runs, so
they count, too. Anything slower only makes the distance longer, so `N`
instructions are always enough.

The numbers are the same on SCPH-1000, SCPH-1001, SCPH-5501 and SCPH-7001
(one console of each).



##   Methodology
The premise: `MTC2`/`CTC2` does not stall while a GTE instruction is in
flight (the CPU continues issuing instructions immediately). The write
reaches the GTE's register file after a small fixed delay. By varying
the number of CPU instructions between the cop2 op and a perturbing
`MTC2`/`CTC2`, the last read of any given input register becomes
visible.

For each (instruction, register) pair, the test runs:
```
  scene_setup           ; reset all GTE inputs to a known baseline
  cop2 op_imm           ; fire the GTE instruction
  nop  x N              ; vary N from 0 upward
  mtc2 canary, $reg     ; perturb the target register
  nop  x 60             ; let the GTE complete
  mfc2 ...              ; read all GTE registers
```
The result, including the written register, is compared against a **baseline**
captured by running the same shape with the write long after the GTE completes.

All of this is one routine smaller than the instruction cache. It runs twice, and
only the second pass counts, so it runs from the cache. A root counter read
before the command and after the write shows that every run takes exactly `N`
cycles more than the one with `N=0`. CPU IRQs are masked.

The two halves of a register are tested one by one, and so are the color and the
CODE byte of RGBC. No input is zero, and no result saturates. A **canary-pre
check** writes the canary before the cop2 op. It has to change the result of every
vertex that uses the register. Without that, a register multiplied by zero, or a
saturated result, would look like `N=0`.

The full test source is in nugget at
[`tests/gte/latency-cached/`](https://github.com/pcsx-redux/nugget/tree/main/tests/gte/latency-cached).



##   Result tables
The tables have `N` as defined in the [Overview](#overview). For a register with
two values, like RT11RT12, it is the larger `N` of the two.

A dash (-) means the instruction does not read that register.

All commands that store a color read the CODE byte of RGBC, even if they don't use
the color in RGBC. They read it later than the color. If only the color changes,
and CODE stays the same, the `N` of the color is enough.

For a register that the command also writes (like IR1-IR3 in CC), `N` covers that,
too: with fewer instructions, the result can replace the written value.

####   Perspective transforms

| Input register  | RTPS (15c) | RTPT (23c) |
|-----------------|-----------:|-----------:|
| VXY0 / VZ0      |        1/2 |        2/3 |
| VXY1 / VZ1      |          - |        8/9 |
| VXY2 / VZ2      |          - |      10/11 |
| RT11RT12        |          0 |          7 |
| RT13RT21        |          1 |          9 |
| RT22RT23        |          2 |         11 |
| RT31RT32        |          0 |          4 |
| RT33            |          0 |          5 |
| TRX / TRY / TRZ |      0/0/0 |      6/9/3 |
| OFX / OFY       |        5/6 |      11/12 |
| H               |          5 |         11 |
| DQA             |          9 |         17 |
| DQB             |          8 |         16 |

####   Lighting (single-vertex)

| Input register  | NCS (14c) | NCCS (17c) | NCDS (19c) |
|-----------------|----------:|-----------:|-----------:|
| VXY0 / VZ0      |       1/2 |        1/2 |        1/2 |
| RGBC, color     |         - |         11 |         12 |
| RGBC, CODE      |        10 |         13 |         15 |
| IR0             |         - |          - |         13 |
| L11L12          |         0 |          0 |          0 |
| L13L21          |         0 |          0 |          0 |
| L22L23          |         0 |          0 |          0 |
| L31L32          |         1 |          1 |          1 |
| L33             |         2 |          2 |          2 |
| LR1LR2          |         4 |          4 |          4 |
| LR3LG1          |         5 |          5 |          5 |
| LG2LG3          |         6 |          6 |          6 |
| LB1LB2          |         7 |          7 |          7 |
| LB3             |         8 |          8 |          8 |
| RBK / GBK / BBK |     3/4/6 |      3/4/6 |      3/4/6 |
| RFC / GFC / BFC |         - |          - |    8/10/11 |

####   Lighting (triple-vertex)

| Input register  | NCT (30c) | NCCT (39c) | NCDT (44c) |
|-----------------|----------:|-----------:|-----------:|
| VXY0 / VZ0      |       1/2 |        1/2 |        1/2 |
| VXY1 / VZ1      |       5/6 |        5/6 |        5/6 |
| VXY2 / VZ2      |     10/11 |      10/11 |      10/11 |
| RGBC, color     |         - |         33 |         37 |
| RGBC, CODE      |        26 |         35 |         40 |
| IR0             |         - |          - |         38 |
| L11L12          |         7 |          7 |          7 |
| L13L21          |         8 |          8 |          8 |
| L22L23          |         9 |          9 |          9 |
| L31L32          |        10 |         10 |         10 |
| L33             |        11 |         11 |         11 |
| LR1LR2          |        20 |         20 |         20 |
| LR3LG1          |        21 |         21 |         21 |
| LG2LG3          |        23 |         23 |         23 |
| LB1LB2          |        23 |         23 |         23 |
| LB3             |        24 |         24 |         24 |
| RBK / GBK / BBK |  19/21/22 |   19/21/22 |   19/21/22 |
| RFC / GFC / BFC |         - |          - |   33/34/36 |

####   Color

| Input register  | CC (11c) | CDP (13c) |
|-----------------|---------:|----------:|
| RGBC, color     |        5 |         6 |
| RGBC, CODE      |        7 |         9 |
| IR0             |        - |         7 |
| IR1 / IR2 / IR3 |    6/7/8 |    7/9/10 |
| LR1LR2          |        0 |         0 |
| LR3LG1          |        0 |         0 |
| LG2LG3          |        0 |         0 |
| LB1LB2          |        1 |         1 |
| LB3             |        2 |         2 |
| RBK / GBK / BBK |    0/0/0 |     0/0/0 |
| RFC / GFC / BFC |        - |     2/4/5 |

####   Depth-cue

| Input register  | DPCS (8c) | DPCT (17c) | DCPL (8c) | INTPL (8c) |
|-----------------|----------:|-----------:|----------:|-----------:|
| RGBC, color     |         1 |          - |         1 |          - |
| RGBC, CODE      |         4 |         13 |         4 |          4 |
| RGB0            |         - |     5/9/14 |         - |          - |
| RGB1            |         - |     5/9/14 |         - |          - |
| RGB2            |         - |     5/9/14 |         - |          - |
| IR0             |         2 |         11 |         2 |          2 |
| IR1 / IR2 / IR3 |         - |          - |     2/3/5 |      2/3/5 |
| RFC / GFC / BFC |     0/0/0 |      6/7/9 |     0/0/0 |      0/0/0 |

DPCT reads the three entries of the Color FIFO one after another, with N=5, 9 and
14. The FIFO is a ring, so which of RGB0, RGB1 and RGB2 is which entry depends on
the number of colors stored before: (RGB0,RGB1,RGB2) have N=(5,9,14), (9,14,5) or
(14,5,9). Each stored color moves on to the next of these cases. N=14 is safe for
all three.

####   Math

| Input register  | SQR (5c) | OP (6c) | NCLIP (8c) |
|-----------------|---------:|--------:|-----------:|
| IR1 / IR2 / IR3 |    0/1/2 |   1/3/2 |          - |
| RT11RT12        |        - |       0 |          - |
| RT22RT23        |        - |       0 |          - |
| RT33            |        - |       0 |          - |
| SXY0            |        - |       - |      0/1/2 |
| SXY1            |        - |       - |      0/1/2 |
| SXY2            |        - |       - |      0/1/2 |

NCLIP reads the SXY FIFO in the same way as DPCT reads the Color FIFO: the numbers
move from register to register with each stored SXY value. N=2 is safe for all
three.

####   Misc

| Input register     | AVSZ3 (5c) | AVSZ4 (6c) | GPF (5c) | GPL (5c) |
|--------------------|-----------:|-----------:|---------:|---------:|
| SZ0                |          - |          0 |        - |        - |
| SZ1 / SZ2 / SZ3    |      0/0/0 |      0/0/0 |        - |        - |
| ZSF3 / ZSF4        |        0/- |        -/0 |        - |        - |
| RGBC, CODE         |          - |          - |        1 |        1 |
| IR0                |          - |          - |        0 |        0 |
| IR1 / IR2 / IR3    |          - |          - |    0/1/2 |    0/1/2 |
| MAC1 / MAC2 / MAC3 |          - |          - |        - |    0/1/2 |

####   MVMVA

MVMVA is parameterized over (mx, v, cv); 8 cycles regardless of
parameter selection. Three documented parameter combinations were
probed:

| Input register  | (RT, V0, TR) | (LL, V0, BK) | (LC, IR, BK) |
|-----------------|-------------:|-------------:|-------------:|
| VXY0 / VZ0      |          1/2 |          1/2 |            - |
| IR1 / IR2 / IR3 |            - |            - |        2/3/5 |
| Selected matrix |    0/0/0/1/2 |    0/0/0/1/2 |    0/0/0/1/2 |
| TR / BK         |        0/0/0 |        0/0/0 |        0/0/0 |

The five numbers of the matrix are the five registers, for example RT11RT12,
RT13RT21, RT22RT23, RT31RT32 and RT33.



##   Patterns

####   The GTE reads its inputs when it needs them
There is no snapshot at the start of the command. Only the commands of up to
8 cycles are done with all their inputs after a few instructions (`N` up to 5).
Longer commands read colors, matrices and depth cueing parameters while they
run.

####   Triple-vertex commands read the parameters for each vertex
RTPT, NCT, NCCT and NCDT read V0, V1 and V2 one after another, and
read the matrices, TR, BK, FC and RGBC again for each vertex. The numbers in the
tables are those of the last vertex. For example, a write to the color in RGBC no
longer changes RGB0, RGB1 and RGB2 of NCCT from N=27, 30 and 33 on.

####   Depth-queue inputs latch latest among RTPS inputs
DQA / DQB are used at the end of the projection pipeline to compute IR0 from
depth: N=9 and 8 for RTPS, 17 and 16 for RTPT.

####   Far Color (FC) latching depends on instruction
DPCS, DCPL and INTPL read FC in their first cycles (N=0). NCDS and NCDT read it
in the depth-cue stage after the light calculation, close to the end of the
command (N=36 of 44 cycles for BFC in NCDT).

####   Commands also use IR1-IR3 when they are not an input
These commands don't read IR1-IR3 as an input, but keep values in them while they
run. A write with fewer than these instructions after the command changes
the result or is lost:

| Register        |  RTPS |    RTPT |    NCS |     NCCS |     NCDS |      NCT |     NCCT |     NCDT |
|-----------------|------:|--------:|-------:|---------:|---------:|---------:|---------:|---------:|
| IR1 / IR2 / IR3 | 7/7/2 | 15/15/8 | 8/9/11 | 12/13/14 | 13/15/16 | 24/26/27 | 34/35/36 | 38/39/41 |

The same can happen with the other registers that a command writes, for example
the FIFOs. Write those after the command has ended.



##   Caveats and methodology limits

####   Code outside the instruction cache
When the code between the cop2 op and the write isn't in the instruction cache,
the CPU waits for the cache line while the GTE goes on. Fewer instructions are
then enough, depending on where they are in the 16-byte line (for example
8 to 10 instead of 23 for LG2LG3 in NCCT). The numbers in the tables are always
enough. Do not use smaller ones that were found with uncached code.

####   Console revisions
The PS2 (PSX mode) and PSone consoles have not been measured.

####   `LWC2`
`LWC2` from the scratchpad has the same `N` as `MTC2`. `LWC2` from main RAM writes
the register later, and needs up to 7 instructions less.

####   GAS does not auto-insert nops
Verified by disassembling the probe code: `cop2 imm25; .rept N\n nop\n .endr; mtc2`
emits exactly N nops between the cop2 op and the mtc2. The
psyq SDK's habit of conservatively padding `cop2` with surrounding nops
does not apply to inline assembly using `.rept`.
