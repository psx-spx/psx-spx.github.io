#   CPU Specifications
The CPU chip (IC103, CXD8530 or CXD8606) holds more than the R3000A core. The
[GTE](gte/geometrytransformationenginegte.md) (COP2), the
[MDEC](mdec/macroblockdecodermdec.md), the [DMA](../system/dmachannels.md) and
[interrupt](../system/interrupts.md) controllers, the
[timers](../system/timers.md), both serial ports
([SIO0](../sio/controllersandmemorycards/index.md) for controllers and memory
cards, [SIO1](../sio/serialinterfacessio.md)) and the
[interfaces to main RAM and the system bus](../system/memorycontrol.md) are
all part of the same chip, as its [pinout](../pinouts/cpu-pinouts.md) and the
[chipset summary](../pinouts/chipset-summary.md) show, even where their pages
sit under System or Serial Ports.<br/>

![CPU chip block diagram](diagrams/cpu-soc.svg)

#### CPU
[CPU Registers](#cpu-registers)<br/>
[CPU Opcode Encoding](#cpu-opcode-encoding)<br/>
[CPU Load/Store Opcodes](#cpu-loadstore-opcodes)<br/>
[CPU ALU Opcodes](#cpu-alu-opcodes)<br/>
[CPU Jump Opcodes](#cpu-jump-opcodes)<br/>
[CPU Coprocessor Opcodes](#cpu-coprocessor-opcodes)<br/>
[CPU Pseudo Opcodes](#cpu-pseudo-opcodes)<br/>

#### System Control Coprocessor (COP0)
[COP0 - Register Summary](#cop0-register-summary)<br/>
[COP0 - Exception Handling](#cop0-exception-handling)<br/>
[COP0 - Misc](#cop0-misc)<br/>
[COP0 - Debug Registers](#cop0-debug-registers)<br/>



##   CPU Registers
All registers are 32bit wide.<br/>
```
  Name       Alias    Common Usage
  R0         zero     Constant (always 0)
  R1         at       Assembler temporary (destroyed by some assembler pseudoinstructions!)
  R2-R3      v0-v1    Subroutine return values, may be changed by subroutines
  R4-R7      a0-a3    Subroutine arguments, may be changed by subroutines
  R8-R15     t0-t7    Temporaries, may be changed by subroutines
  R16-R23    s0-s7    Static variables, must be saved by subs
  R24-R25    t8-t9    Temporaries, may be changed by subroutines
  R26-R27    k0-k1    Reserved for kernel (destroyed by some IRQ handlers!)
  R28        gp       Global pointer (rarely used)
  R29        sp       Stack pointer
  R30        fp(s8)   Frame Pointer, or 9th Static variable, must be saved
  R31        ra       Return address (used so by JAL,BLTZAL,BGEZAL opcodes)
  -          pc       Program counter
  -          hi,lo    Multiply/divide results, may be changed by subroutines
```
R0 is always zero.<br/>
R31 can be used as a general purpose register, but JAL, BLTZAL and BGEZAL store
the return address in it. JALR can optionally store the return address in R31,
or in R1..R30. Exceptions store the return address in cop0r14 (EPC).<br/>
Exception handlers cannot preserve all registers. Before returning, they must
load the return address into a general purpose register (conventionally R26 aka
K0). So be careful not to use that register, unless you are 100% sure that no
interrupts and no other exceptions can occur. Some exception handlers might
also destroy R27 aka K1, though the exception handler in the PSX Kernel leaves
that register unchanged.<br/>
Some assemblers internally use R1 aka AT as a scratch register for some pseudo
opcodes. This includes a "sw rx,imm32" pseudo opcode, which is nearly impossible
to separate from the normal "sw rx,imm16" opcode. So be careful not to use R1,
unless you can trust your assembler not to destroy that register.<br/>

#### R29 (SP) - Full Decrementing Wasted Stack Pointer
The CPU doesn't explicitly have stack-related registers or opcodes. By
convention, R29 is used as stack pointer (SP). The stack can be accessed with
normal load/store opcodes. These do not automatically increase/decrease SP, so
the SP register must be manually modified to (de-)allocate data.<br/>
The PSX BIOS is using "Full Decrementing Wasted Stack":<br/>

- Decrementing means that SP gets decremented when allocating data. That's
  common for most CPUs.
- Full means that SP points to the first allocated word on the stack. The
  allocated memory is at SP+0 and above, free memory is at SP-1 and below.
- Wasted means that when calling a sub-function with N parameters, the caller
  must pre-allocate N words on the stack. The sub-function may freely use and
  destroy these words, which are at [SP+0..N\*4-1].

For example, "push ra,r16,r17" would be implemented as:<br/>
```
  sub  sp,20h
  mov  [sp+14h],ra
  mov  [sp+18h],r16
  mov  [sp+1Ch],r17
```
where the allocated 20h bytes have the following purpose:<br/>
```
  [sp+00h..0Fh]  wasted stack (may, or may not, be used by sub-functions)
  [sp+10h..13h]  8-byte alignment padding (not used)
  [sp+14h..1Fh]  pushed registers
```




##   CPU Opcode Encoding
#### Primary opcode field (Bit 26..31)
```
  00h=SPECIAL 08h=ADDI  10h=COP0 18h=N/A   20h=LB   28h=SB   30h=LWC0 38h=SWC0
  01h=BcondZ  09h=ADDIU 11h=COP1 19h=N/A   21h=LH   29h=SH   31h=LWC1 39h=SWC1
  02h=J       0Ah=SLTI  12h=COP2 1Ah=N/A   22h=LWL  2Ah=SWL  32h=LWC2 3Ah=SWC2
  03h=JAL     0Bh=SLTIU 13h=COP3 1Bh=N/A   23h=LW   2Bh=SW   33h=LWC3 3Bh=SWC3
  04h=BEQ     0Ch=ANDI  14h=N/A  1Ch=N/A   24h=LBU  2Ch=N/A  34h=N/A  3Ch=N/A
  05h=BNE     0Dh=ORI   15h=N/A  1Dh=N/A   25h=LHU  2Dh=N/A  35h=N/A  3Dh=N/A
  06h=BLEZ    0Eh=XORI  16h=N/A  1Eh=N/A   26h=LWR  2Eh=SWR  36h=N/A  3Eh=N/A
  07h=BGTZ    0Fh=LUI   17h=N/A  1Fh=N/A   27h=N/A  2Fh=N/A  37h=N/A  3Fh=N/A
```

#### Secondary opcode field (Bit 0..5) (when Primary opcode = 00h)
```
  00h=SLL   08h=JR      10h=MFHI 18h=MULT  20h=ADD  28h=N/A  30h=N/A  38h=N/A
  01h=N/A   09h=JALR    11h=MTHI 19h=MULTU 21h=ADDU 29h=N/A  31h=N/A  39h=N/A
  02h=SRL   0Ah=N/A     12h=MFLO 1Ah=DIV   22h=SUB  2Ah=SLT  32h=N/A  3Ah=N/A
  03h=SRA   0Bh=N/A     13h=MTLO 1Bh=DIVU  23h=SUBU 2Bh=SLTU 33h=N/A  3Bh=N/A
  04h=SLLV  0Ch=SYSCALL 14h=N/A  1Ch=N/A   24h=AND  2Ch=N/A  34h=N/A  3Ch=N/A
  05h=N/A   0Dh=BREAK   15h=N/A  1Dh=N/A   25h=OR   2Dh=N/A  35h=N/A  3Dh=N/A
  06h=SRLV  0Eh=N/A     16h=N/A  1Eh=N/A   26h=XOR  2Eh=N/A  36h=N/A  3Eh=N/A
  07h=SRAV  0Fh=N/A     17h=N/A  1Fh=N/A   27h=NOR  2Fh=N/A  37h=N/A  3Fh=N/A
```

#### Opcode/Parameter Encoding
```
  31..26 |25..21|20..16|15..11|10..6 |  5..0  |
   6bit  | 5bit | 5bit | 5bit | 5bit |  6bit  |
  -------+------+------+------+------+--------+------------
  000000 | N/A  | rt   | rd   | imm5 | 0000xx | shift-imm
  000000 | rs   | rt   | rd   | N/A  | 0001xx | shift-reg
  000000 | rs   | N/A  | N/A  | N/A  | 001000 | jr
  000000 | rs   | N/A  | rd   | N/A  | 001001 | jalr
  000000 | <-----comment20bit------> | 00110x | sys/brk
  000000 | N/A  | N/A  | rd   | N/A  | 0100x0 | mfhi/mflo
  000000 | rs   | N/A  | N/A  | N/A  | 0100x1 | mthi/mtlo
  000000 | rs   | rt   | N/A  | N/A  | 0110xx | mul/div
  000000 | rs   | rt   | rd   | N/A  | 10xxxx | alu-reg
  000001 | rs   | 00000| <--immediate16bit--> | bltz
  000001 | rs   | 00001| <--immediate16bit--> | bgez
  000001 | rs   | 10000| <--immediate16bit--> | bltzal
  000001 | rs   | 10001| <--immediate16bit--> | bgezal
  00001x | <---------immediate26bit---------> | j/jal
  00010x | rs   | rt   | <--immediate16bit--> | beq/bne
  00011x | rs   | 00000| <--immediate16bit--> | blez/bgtz
  001xxx | rs   | rt   | <--immediate16bit--> | alu-imm
  001111 | N/A  | rt   | <--immediate16bit--> | lui-imm
  100xxx | rs   | rt   | <--immediate16bit--> | load rt,[rs+imm]
  101xxx | rs   | rt   | <--immediate16bit--> | store rt,[rs+imm]
  x1xxxx | <------coprocessor specific------> | coprocessor (see below)
```

#### Coprocessor Opcode/Parameter Encoding
```
  31..26 |25..21|20..16|15..11|10..6 |  5..0  |
   6bit  | 5bit | 5bit | 5bit | 5bit |  6bit  |
  -------+------+------+------+------+--------+------------
  0100nn |0|0000| rt   | rd   | N/A  | 000000 | MFCn rt,rd_dat  ;rt = dat
  0100nn |0|0010| rt   | rd   | N/A  | 000000 | CFCn rt,rd_cnt  ;rt = cnt
  0100nn |0|0100| rt   | rd   | N/A  | 000000 | MTCn rt,rd_dat  ;dat = rt
  0100nn |0|0110| rt   | rd   | N/A  | 000000 | CTCn rt,rd_cnt  ;cnt = rt
  0100nn |0|1000|00000 | <--immediate16bit--> | BCnF target ;jump if false
  0100nn |0|1000|00001 | <--immediate16bit--> | BCnT target ;jump if true
  0100nn |1| <--------immediate25bit--------> | COPn imm25
  010000 |1|0000| N/A  | N/A  | N/A  | 000001 | COP0 01h  ;=TLBR, unused on PS1
  010000 |1|0000| N/A  | N/A  | N/A  | 000010 | COP0 02h  ;=TLBWI, unused on PS1
  010000 |1|0000| N/A  | N/A  | N/A  | 000110 | COP0 06h  ;=TLBWR, unused on PS1
  010000 |1|0000| N/A  | N/A  | N/A  | 001000 | COP0 08h  ;=TLBP, unused on PS1
  010000 |1|0000| N/A  | N/A  | N/A  | 010000 | COP0 10h  ;=RFE
  1100nn | rs   | rt   | <--immediate16bit--> | LWCn rt_dat,[rs+imm]
  1110nn | rs   | rt   | <--immediate16bit--> | SWCn rt_dat,[rs+imm]
```

#### Illegal Opcodes
All opcodes that are marked as "N/A" in the Primary and Secondary opcode tables
are causing a Reserved Instruction Exception (excode=0Ah), whatever the other
bits are.<br/>
The unused operand bits (eg. Bit21-25 for LUI opcode) should be usually zero.
Nonzero values are ignored and do not cause exceptions, with one exception:
blez and bgtz do use the rt field (Bit16-20), see
[jumps and branches](#jumps-and-branches).<br/>
Bcondz (primary opcode 01h) accepts all values in Bit16-20: Bit16 selects
bltz (0) or bgez (1), and only the values 10h and 11h write to ra.<br/>
For coprocessor opcodes with Bit25=0 (and the coprocessor enabled), the values
0Ch in Bit21-25 is the same as 08h (BCnF/BCnT), and 1, 3, 5, 7, 9..0Bh and
0Dh..0Fh do nothing. For COP0 opcodes with Bit25=1, only Bit0-4 are decoded:
01h, 02h, 06h, 08h cause a Reserved Instruction Exception, 10h is RFE, and all
others do nothing.<br/>



##   CPU Load/Store Opcodes
#### Load instructions
```
  lb  rt,imm(rs)    rt=[imm+rs]  ;byte sign-extended
  lbu rt,imm(rs)    rt=[imm+rs]  ;byte zero-extended
  lh  rt,imm(rs)    rt=[imm+rs]  ;halfword sign-extended
  lhu rt,imm(rs)    rt=[imm+rs]  ;halfword zero-extended
  lw  rt,imm(rs)    rt=[imm+rs]  ;word
```
Load instructions can read from the data cache. If the data is not in the cache,
or if the memory region is uncached, then the CPU gets halted until it has read
the data. However, the PSX doesn't have a data cache.<br/>
Load and store instructions can generate address error exceptions if the memory
address is not properly aligned, see
[Load/Store Alignment](#loadstore-alignment). Additionally, accessing certain
invalid memory locations will cause a bus error exception. If an exception
occurs during a load instruction, the rt register is left untouched.<br/>

#### Caution - Load Delay
The loaded data is NOT available to the next opcode: the target register isn't
updated until the next opcode has completed. If the next opcode tries to read
from the load destination register, then it usually receives the OLD value of
that register. This does not apply if an IRQ or another exception occurs between
the load and the next opcode. In that case the load does finish. The exception
handler already sees the NEW value (tested with LW, MFC0, MFC2 and CFC2). So does
the next opcode when it is executed after returning from an interrupt (tested
with LW). Stores have no such delay.<br/>
MFC2/CFC2 also have a 1-instruction delay until the target register is loaded with its new value (more info in the GTE section).<br/>

#### Load Timing
As mentioned above, the PSX has no data cache, so every load reads through to
memory and halts the CPU until the data arrives. The number of CPU cycles per lw
depends on what is accessed. The figures below are measured on hardware. They
include the 1-cycle issue, but not the load-delay slot:
```
  Scratchpad (1F800000h..)      1 cycle    ;on-chip SRAM, no bus access
  On-die I/O (IRQ/DMA/timers)   5 cycles   ;one shared decoder
  Main RAM (KUSEG/KSEG0/KSEG1)  7 cycles   ;plus occasional DRAM-refresh stalls
  BIOS ROM (1FC00000h..)        27 or 33   ;8bit ROM, programmable bus delay
```
The scratchpad is the (otherwise unused) data-cache SRAM addressed directly, so
it reads as fast as a register. All on-die I/O registers read at the same 5
cycles regardless of which one, as they share a single decoder. Cached (KSEG0)
and uncached (KSEG1) accesses to main RAM cost the same, as there's no data
cache to speed up the "cached" mirror. The main RAM figure is slightly variable:
DRAM refresh cycles occasionally collide with a read and stall it for a few
extra cycles, so a tight read loop averages a little above 7 cycles.<br/>
The BIOS ROM figure depends on the memory-control registers. It is 27 cycles with
DEV2 at 0013243Fh and COM\_DELAY at 00031125h. It is 33 cycles once the BIOS
CD-ROM read code has set COM\_DELAY to 0000132Ch, because its floating period
then goes from 1 to 3 cycles between the four bytes.<br/>

#### Load Shadow
The "CPU halted until the data arrives" above is only partly true for a slow
load: the bus access overlaps the following instructions, as long as they don't
use the loaded register and don't start another bus access. The overlap is not
complete, though. Following an on-die load (5 cycles back-to-back) with N
independent nops, and measuring the cost beyond those nops:
```
  lw + 0 nop     +4 cycles/load   ;back-to-back, nothing to overlap
  lw + 1..3 nop  falling
  lw + 4 nop     +2 cycles/load   ;overlap saturated
  lw + 7 nop     +2 cycles/load   ;no further improvement
```
So roughly half of the access hides behind trailing independent instructions,
and about 2 cycles/load of bus occupancy remains no matter how much unrelated
work follows (saturating after about 4 instructions). A load followed by enough
unrelated work therefore costs about 3 cycles (1 issue plus ~2 irreducible)
rather than the full 5.<br/>

#### Store instructions
```
  sb  rt,imm(rs)    [imm+rs]=(rt AND FFh)   ;store 8bit
  sh  rt,imm(rs)    [imm+rs]=(rt AND FFFFh) ;store 16bit
  sw  rt,imm(rs)    [imm+rs]=rt             ;store 32bit
```
Store operations are passed to the write-queue, so they can execute within a
single clock cycle. If the write-queue is full, the CPU gets halted until there's
room in the queue. For more information on the write-queue, visit [this page](https://psx-spx.consoledev.net/ps1/system/memorymap/#write-queue).<br/>

#### Caution - 8/16-bit writes to certain IO registers
During an 8-bit or 16-bit store, all 32 bits of the GPR are placed on the bus.
As such, when writing to certain 32-bit IO registers with an 8 or 16-bit store, it will behave like a 32-bit store, using the register's full value.
The soundscope on some shells is known to rely on this, as it uses `sh` to write to certain DMA registers.
If this is not properly emulated, the soundscope will hang, waiting for an interrupt that will never be fired.<br/>

#### Load/Store Alignment
Halfword addresses (lh/lhu/sh) must be aligned by 2, word addresses (lw/sw) must
be aligned by 4. Trying to access mis-aligned addresses will cause an address
error exception. There's no alignment restriction for bytes. lwl/lwr/swl/swr
force align the memory address, so they can't access misaligned addresses.<br/>

#### Unaligned Load/Store
```
  lwr   rt,imm(rs)     load right bits of rt from memory (usually imm+0)
  lwl   rt,imm(rs)     load left  bits of rt from memory (usually imm+3)
  swr   rt,imm(rs)     store right bits of rt to memory (usually imm+0)
  swl   rt,imm(rs)     store left  bits of rt to memory (usually imm+3)
```
There's no delay required between lwl and lwr, so you can use them directly
following each other, eg. to load a word anywhere in memory without regard to
alignment:<br/>
```
  lwl   r2,$0003(t0)   ;\no delay required between these
  lwr   r2,$0000(t0)   ;/(although both access r2)
  nop                  ;-requires load delay HERE (before reading from r2)
  and   r2,r2,0ffffh   ;-access r2 (eg. reducing it to unaligned 16bit data)
```
The order of the two doesn't matter. An instruction reading r2 right after the
second load, without the nop, still gets the value r2 had before the lwl. With
t0=N\*4+1, the lwl takes the byte at N\*4+4 and the lwr the three bytes at
N\*4+1..3:<br/>

![lwl/lwr pair loading the unaligned word at N*4+1](diagrams/lwl-lwr-pair.svg)

The same merge works with a plain load still in its delay slot: a lwl or lwr
right after "lw r2,..." merges its bytes into the word that lw is loading, not
into the older contents of r2.<br/>

#### Unaligned Load/Store (Details)
LWR/SWR transfers the right (=lower) bits of Rt, up-to 32bit memory boundary:<br/>
```
  lwr/swr [N*4+0]     transfer whole 32bit of Rt to/from [N*4+0..3]
  lwr/swr [N*4+1]     transfer lower 24bit of Rt to/from [N*4+1..3]
  lwr/swr [N*4+2]     transfer lower 16bit of Rt to/from [N*4+2..3]
  lwr/swr [N*4+3]     transfer lower  8bit of Rt to/from [N*4+3]
```
LWL/SWL transfers the left (=upper) bits of Rt, down-to 32bit memory boundary:<br/>
```
  lwl/swl [N*4+0]     transfer upper  8bit of Rt to/from [N*4+0]
  lwl/swl [N*4+1]     transfer upper 16bit of Rt to/from [N*4+0..1]
  lwl/swl [N*4+2]     transfer upper 24bit of Rt to/from [N*4+0..2]
  lwl/swl [N*4+3]     transfer whole 32bit of Rt to/from [N*4+0..3]
```
The CPU has four separate byte-access signals, so, within a 32bit location, it
can transfer all fragments of Rt at once (including for odd 24bit amounts). The
transferred data is not zero- or sign-expanded, eg. when transferring 8bit
data, the other 24bit of Rt and [mem] will remain intact.<br/>

Memory is little-endian: the byte at N\*4+n holds bits 8n+7..8n of the word.
The diagrams below draw each word with its highest address on the left, so
every byte sits above the register bits it lines up with, and the arrows show
how far each instruction shifts the bytes it moves. The values are what the
instructions leave behind starting from rt=AABBCCDDh and a memory word of
44332211h.<br/>

=== "lwl"

    ![lwl, the four alignment cases](diagrams/lwl.svg)

=== "lwr"

    ![lwr, the four alignment cases](diagrams/lwr.svg)

=== "swl"

    ![swl, the four alignment cases](diagrams/swl.svg)

=== "swr"

    ![swr, the four alignment cases](diagrams/swr.svg)

On an aligned address, a single "lwr rt,N\*4+0" or "lwl rt,N\*4+3" loads the
whole word, the same as lw, and "swr rt,N\*4+0" or "swl rt,N\*4+3" stores the
whole word, the same as sw. These never raise an address error, so either one
alone can stand in for lw or sw on an address known to be aligned.<br/>



##   CPU ALU Opcodes
#### arithmetic instructions
```
  add   rd,rs,rt         rd=rs+rt (with overflow trap)
  addu  rd,rs,rt         rd=rs+rt
  sub   rd,rs,rt         rd=rs-rt (with overflow trap)
  subu  rd,rs,rt         rd=rs-rt
  addi  rt,rs,imm        rt=rs+(-8000h..+7FFFh) (with ov.trap)
  addiu rt,rs,imm        rt=rs+(-8000h..+7FFFh)
```
The opcodes "with overflow trap" do trigger an exception (and leave rd
unchanged) in case of overflows.<br/>

#### comparison instructions
```
  slt   rd,rs,rt  if rs<rt (signed comparison) then rd=1 else rd=0
  sltu  rd,rs,rt  if rs<rt (unsigned comparison) then rd=1 else rd=0
  slti  rt,rs,imm if rs<(sign-extended immediate in range [-8000h..+7FFFh], signed comparison) then rt=1 else rt=0
  sltiu rt,rs,imm if rs<(sign-extended immediate in range [0..7FFFh] U [FFFF8000h..FFFFFFFFh], unsigned comparison) then rt=1 else rt=0
```

#### logical instructions
```
  and  rd,rs,rt         rd = rs AND rt
  or   rd,rs,rt         rd = rs OR  rt
  xor  rd,rs,rt         rd = rs XOR rt
  nor  rd,rs,rt         rd = FFFFFFFFh XOR (rs OR rt)
  andi rt,rs,imm        rt = rs AND (0000h..FFFFh)
  ori  rt,rs,imm        rt = rs OR  (0000h..FFFFh)
  xori rt,rs,imm        rt = rs XOR (0000h..FFFFh)
```

#### shifting instructions
```
  sllv rd,rt,rs          rd = rt SHL (rs AND 1Fh)
  srlv rd,rt,rs          rd = rt SHR (rs AND 1Fh)
  srav rd,rt,rs          rd = rt SAR (rs AND 1Fh)
  sll  rd,rt,imm         rd = rt SHL (00h..1Fh)
  srl  rd,rt,imm         rd = rt SHR (00h..1Fh)
  sra  rd,rt,imm         rd = rt SAR (00h..1Fh)
  lui  rt,imm            rt = (0000h..FFFFh) SHL 16
```
Unlike many other opcodes, shifts use 'rt' as second (not third) operand.<br/>
The hardware does NOT generate exceptions on SHL overflows.<br/>

#### Multiply/divide
```
  mult   rs,rt           hi:lo = rs*rt (signed)
  multu  rs,rt           hi:lo = rs*rt (unsigned)
  div    rs,rt           lo = rs/rt, hi=rs mod rt (signed)
  divu   rs,rt           lo = rs/rt, hi=rs mod rt (unsigned)
  mfhi   rd              rd=hi  ;move from hi
  mflo   rd              rd=lo  ;move from lo
  mthi   rs              hi=rs  ;move to hi
  mtlo   rs              lo=rs  ;move to lo
```
The mul/div opcodes start the multiply/divide operation. Starting it takes only a
single clock cycle. Trying to read the result from the hi/lo registers while the
operation is busy will halt the CPU until the mul/div has completed. For
multiply, the execution time depends on rs only, rt has no effect. For example,
"small\*large" can be much faster than "large\*small".<br/>
```
  __multu_execution_time_____________________________________________________
  Fast  (6 cycles)   rs = 00000000h..000007FFh
  Med   (9 cycles)   rs = 00000800h..000FFFFFh
  Slow  (13 cycles)  rs = 00100000h..FFFFFFFFh
  __mult_execution_time_____________________________________________________
  Fast  (6 cycles)   rs = 00000000h..000007FFh, or rs = FFFFF800h..FFFFFFFFh
  Med   (9 cycles)   rs = 00000800h..000FFFFFh, or rs = FFF00000h..FFFFF7FFh
  Slow  (13 cycles)  rs = 00100000h..7FFFFFFFh, or rs = 80000000h..FFEFFFFFh
  __divu/div_execution_time________________________________________________
  Fixed (36 cycles)  regardless of rs and rt values, rt=0 included
```
For example, when executing "multu 123h,12345678h" and "mflo r1", one can
insert up to six (cached) ALU opcodes, or read one value from PSX Main RAM
(which takes 7 cycles, see Load Timing) between the "multu" and "mflo" opcodes without
additional slowdown.<br/>
Starting a mul/div while the previous one is still busy doesn't wait for it:
the new operation replaces the old one, and hi/lo are ready after the new
operation's own execution time. For example, "mult" with a slow rs followed
directly by "mult" with a fast rs stalls a following "mflo" for 6 cycles, not 19,
and "div" followed directly by "mult" stalls it for 6, not 42.<br/>
mthi and mtlo don't wait for a busy multiply either. They abort it, and the other
register is left with a partial value, which is neither its old contents nor the
result. For example, "mthi" directly after "mult" leaves lo holding rs.<br/>
The hardware does NOT generate exceptions on divide overflows. Instead, divide
errors return the following values:<br/>
```
  Opcode  Rs              Rt       Hi/Remainder  Lo/Result
  divu    0..FFFFFFFFh    0   -->  Rs            FFFFFFFFh
  div     0..+7FFFFFFFh   0   -->  Rs            -1
  div     -80000000h..-1  0   -->  Rs            +1
  div     -80000000h      -1  -->  0             -80000000h
```
For divu, the result is more or less correct: it is as close to infinite as
possible. For div, the results are wrong, about as far away from the desired
result as possible.<br/>
Note: MIPS documents ask for two opcodes between mfhi/mflo and a following
mult/multu/div/divu/mthi/mtlo, and compilers insert them. The reason given is
that an interrupt on the mfhi/mflo makes it run again, after the write has
already begun. That did not happen on SCPH-1000, SCPH-1001, SCPH-5501 and
SCPH-7001: mfhi/mflo always returned the old value, with the write 1 to 3 opcodes
behind it, in cached and uncached code, with no interrupt, and with an interrupt
(EPC) on the mfhi/mflo or on the write. The same goes for a mfhi/mflo that is
waiting for an earlier mult or div (tested on SCPH-5501 only).<br/>



##   CPU Jump Opcodes
#### jumps and branches
Note that the instruction following the branch will always be executed.<br/>
```
  j      dest        pc=(pc and F0000000h)+(imm26bit*4)
  jal    dest        pc=(pc and F0000000h)+(imm26bit*4),ra=$+8
  jr     rs          pc=rs
  jalr (rd,)rs(,rd)  pc=rs, rd=$+8 ;see caution
  beq    rs,rt,dest  if rs=rt  then pc=$+4+(-8000h..+7FFFh)*4
  bne    rs,rt,dest  if rs<>rt then pc=$+4+(-8000h..+7FFFh)*4
  bltz   rs,dest     if rs<0   then pc=$+4+(-8000h..+7FFFh)*4
  bgez   rs,dest     if rs>=0  then pc=$+4+(-8000h..+7FFFh)*4
  bgtz   rs,dest     if rs>0   then pc=$+4+(-8000h..+7FFFh)*4
  blez   rs,dest     if rs<=0  then pc=$+4+(-8000h..+7FFFh)*4
  bltzal rs,dest     if rs<0   then pc=$+4+(..)*4; ra=$+8; 
  bgezal rs,dest     if rs>=0  then pc=$+4+(..)*4; ra=$+8;
```

jr/jalr can be used to jump to an unaligned address, in which case an address error (AdEL) exception will be raised on the next instruction fetch.<br/>
bltzal/bgezal will always place the return address in $ra, whether or not the branch is taken. If `rs` is $ra, then the value used for the comparison is $ra's value before linking.<br/>
blez/bgtz compare rs with the register in the rt field, which must be 0 (r0) for the opcode to work as described. With another register there, blez jumps if rs<0 or rs=rt, and bgtz jumps if neither is true.<br/>

#### JALR cautions
Caution: The JALR source code syntax varies. IDT79R3041 specs say "jalr rs,rd",
but MIPS32 specs say "jalr rd,rs".<br/>
Moreover, JALR may not use the same register for both operands (eg. "jalr
r31,r31"), because doing so would destroy the target address. Normally that is
no problem. It can be a problem if an IRQ occurs between the JALR opcode and the
following branch delay opcode. In that case BD gets set, and EPC points "back" to
the JALR opcode, so JALR is executed twice, with the destroyed target address in
the second execution.<br/>

#### exception opcodes
Unlike for jump/branch opcodes, exception opcodes are immediately executed (ie.
without executing the following opcode).<br/>
```
  syscall  imm20        generates a system call exception
  break    imm20        generates a breakpoint exception
```
The 20bit immediate doesn't affect the CPU (however, the exception handler may
interpret it by software; by examining the opcode bits at [epc], or at [epc+4]
when Cause.BD is set).<br/>



##   CPU Coprocessor Opcodes
#### Coprocessor Instructions (COP0..COP3)
```
  mfc# rt,rd       ;rt = cop#datRd ;data regs
  cfc# rt,rd       ;rt = cop#cntRd ;control regs
  mtc# rt,rd       ;cop#datRd = rt ;data regs
  ctc# rt,rd       ;cop#cntRd = rt ;control regs
  cop# imm25       ;exec cop# command 0..1FFFFFFh
  lwc# rt,imm(rs)  ;cop#dat_rt = [rs+imm]  ;word
  swc# rt,imm(rs)  ;[rs+imm] = cop#dat_rt  ;word
  bc#f dest        ;if cop#flg=false then pc=$+disp
  bc#t dest        ;if cop#flg=true  then pc=$+disp
  rfe              ;return from exception (COP0)
  tlb<xx>          ;virtual memory related (COP0), unused in the PS1
```
The tlb-opcodes (tlbr,tlbwi,tlbwr,tlbp) are not implemented, they cause a
Reserved Instruction Exception (excode=0Ah).<br/>

#### Coprocessor Branches
None of the four coprocessors drives the condition input, so it always reads
as false, including COP2 while a GTE command is running or when FLAG.31 is
set. With the coprocessor enabled in SR, bc#f always branches and bc#t never
does. The delay slot is executed either way.<br/>
Bit 1 of the rt field is ignored: rt=2 behaves as bc#f and rt=3 as bc#t, with
no branch-likely nullification of the delay slot.<br/>
With the coprocessor disabled in SR (SR.Bit28..31), both opcodes cause a
Coprocessor Unusable Exception (excode=0Bh, Cause.CE=#). That applies to bc0f
and bc0t as well, even in kernel mode, where mfc0 and mtc0 work regardless of
SR.Bit28.<br/>

#### Caution - Load Delay
When reading from a coprocessor register, the next opcode cannot use the
destination register as operand. This is much the same as the
[Load Delay](#caution-load-delay) that occurs when reading from memory.<br/>
Reportedly, the Load Delay applies for the next TWO opcodes after coprocessor
reads. That is wrong for COP2: MFC2 and CFC2 are finished after ONE opcode. COP0
reads seem to be the same.<br/>

#### Caution - Store Delay
In some cases, a similar delay occurs when writing to a coprocessor register.
COP0 is more or less free of store delays, eg. one can read from a cop0 register
immediately after writing to it. The only known exception is the cop2 enable bit
in cop0r12.bit30. The first two opcodes after the MTC0 still see the old setting,
both when setting and when clearing that bit. This is counted in opcodes, not in
clock cycles.<br/>
Writing to cop2 registers has a delay of 2 clock cycles, see
[GTE Load Delay Slots](gte/geometrytransformationenginegte.md#gte-load-delay-slots)
for how many opcodes each command needs after each write. Special cases like
writing to IRGB (which does additionally affect IR1,IR2,IR3) take 3 cycles until
the result can be read from IR1 and IR2, and 2 cycles for IR3.<br/>
Note that the cop2 register delays are counted in numbers of clock cycles (not in numbers
of opcodes). For 3 cycle delay, one must usually insert 3 cached opcodes (or
one uncached opcode).<br/>



##   CPU Pseudo Opcodes
#### Pseudo instructions (native/spasm)
```
  nop                  ;alias for sll r0,r0,0
  move rd,rs           ;alias for addu rd,rs,r0
  la   rx,imm32        ;load address   (alias for lui rx / addiu rx)
  li   rx,imm32        ;load immediate (alias for lui rx / ori   rx)
  li   rx,imm16        ;load immediate (alias for ori, range 0..FFFFh)
  li   rx,-imm15       ;load immediate (alias for addiu, range -1..-8000h)
  li   rx,imm16*10000h ;load immediate (alias for lui)
  lw   rx,imm32        ;load from address (lui rx / lw rx,rx)
  sw   rx,imm32        ;store to address  (lui r1 / sw rx,r1) (destroys r1!)
  lb,lh,lwl,lwr,lbu,lhu;as above pseudo lw
  sb,sh,swl,swr        ;as above pseudo sw (ie. also destroys r1!)
  alu  rx,op           ;alias for alu  rx,rx,op
  alu(u) rx,rx,imm     ;alias for alui(u) rx,rx,imm
  jalr  rx             ;alias for jalr (RA,)rx(,RA)
  subi(u) rt,rs,imm    ;alias for addi(u) rt,rs,-imm
  beqz rx,dest         ;alias for beq rx,r0,dest
  bnez rx,dest         ;alias for bne rx,r0,dest
  b   dest             ;alias for beq r0,r0,dest (jump relative/spasm)
  bra dest             ;alias for bgez r0, r0, dest
  bal dest             ;alias for bgezal r0, r0, dest
```

#### Directives (native)
```
  org imm        ;self-explaining (but, default=$80010000 for spasm!)
  align imm      ;self-explaining (probably zeropadded?)
  db n(,n(..)))  ;define 8bit data value(s) or quoted ASCII strings
  dh n(,n(..)))  ;define 16bit data value(s)
  dw n(,n(..)))  ;define 32bit data value(s) (not 16bit data!)
  dcb len,value  ;fill <len> bytes by <value> (different from DCB on ARM CPUs)
  xyz            ;define label "xyz" at current address (without colon)
  xyz equ n      ;assign value n to xyz
  xyz = n        ;probably same/similar as "equ"
  ;xyz           ;comments invoked with semicolon (spasm)
  incbin file.bin       ;import binary file
  include file.asm      ;import asm file
  zero           ;alias for r0
  >imm32         ;alias for i/10000h (needs +1 for LW/SW offsets if bit15 set)
  <imm32         ;alias for (i AND 0FFFFh), used for SW(+/-) and ORI(+)?
  end       ;N/A ;no "end" or ".end" directive needed/used by spasm
  r1 aka at ;N/A ;some assemblers may (optionally) refuse to use r1/at
```

#### Syntax for unknown assembler (for pad.s)
It uses "0x" for HEX values (but doesn't use "$" for registers).<br/>
It uses "#" instead of ";" for comments.<br/>
It uses ":" for labels.<br/>
The assembler has at least one directive: ".byte" (equivalent to "db" on other
assemblers).<br/>
It is unknown which assembler is used for that syntax. It could possibly be the
Psy-Q assembler.<br/>



##   COP0 - Register Summary
#### COP0 Register Summary
|   Number    | Mnemonic | Name | R/W |
|-------------|----------|------|-----|
| cop0r0-r2   | N/A      | | |
| cop0r3      | BPC      | Breakpoint Program Counter | R/W |
| cop0r4      | N/A      | | |
| cop0r5      | BDA      | Breakpoint Data Address | R/W |
| cop0r6      | TAR      | Target Address | R |
| cop0r7      | DCIC     | Debug and Cache Invalidate Control | R/W |
| cop0r8      | BadA     | Bad Address | R |
| cop0r9      | BDAM     | Breakpoint Data Address Mask | R/W |
| cop0r10     | N/A      | | |
| cop0r11     | BPCM     | Breakpoint Program Counter Mask | R/W |
| cop0r12     | SR       | Status Register | R/W |
| cop0r13     | CAUSE    | Cause of the last exception | R |
| cop0r14     | EPC      | Exception Program Counter | R |
| cop0r15     | PRID     | Processor Revision Identifier | R |
| cop0r16-r31 | N/A      | | |
| cop0r32-r63 | N/A      | Control regs | |

##   COP0 - Exception Handling
#### cop0r13 - CAUSE - (Read-only, except, Bit8-9 are R/W)
Describes the most recently recognised exception.

| Bits  | Mnemonic | Description     |
|-------|----------|-----------------|
| 0-1   |          | Not used (zero) |
| 2-6   | ExcCode  | Exception code (see below) |
| 7     |          | Not used (zero) |
| 8-9   | Sw       | Software Interrupts (R/W) |
| 10-15 | IP       | Interrupt pending field |
| 16-27 |          | Not used (zero) |
| 28-29 | CE       | Coprocessor number, for Coprocessor Unusable |
| 30    | BT       | Branch taken, when BD is set |
| 31    | BD       | Exception in a branch delay slot |

- Sw: write to these bits to manually cause an exception. Clear them before
  returning from the exception handler.
- IP: as long as any of the bits are set they will cause an interrupt if the
  corresponding bit is set in IM. On the PSX only bit 10 is connected, to the
  interrupt controller, see [Interrupt lines](#interrupt-lines).
- CE: contains the coprocessor number if the exception occurred because of a
  coprocessor instruction for a coprocessor which wasn't enabled in SR. Other
  exceptions overwrite it, too:
    - Syscall, address error, overflow, reserved instruction and software
      interrupts leave bits 27-26 of the opcode that has caused the exception.
      When BD is set, that is not the branch at EPC.
    - A data bus error leaves bits 27-26 of the opcode that follows the one EPC
      points to (1 for ORI, 2 for XORI, 0 for NOP). When BD is set, it leaves
      those of the opcode executed after the delay slot.
    - A jump to an address that cannot be fetched leaves bits 27-26 of the opcode
      in the jump's delay slot.
- BT: when BD is set, BT determines whether the branch is taken. If BT is set,
  too, the Target Address Register holds the destination address of the branch,
  which is where execution continues after the delay slot.
- BD: is set when EPC points to the branch instruction instead of the
  instruction in the branch delay slot, where the exception occurred.

ExcCode values:

|  Value  | Mnemonic | Description |
|---------|----------|-------------|
| 00h     | INT      | External Interrupt |
| 01h     | MOD      | TLB modification (none such in PSX) |
| 02h     | TLBL     | TLB load (none such in PSX) |
| 03h     | TLBS     | TLB store (none such in PSX) |
| 04h     | AdEL     | Address error, Data load or Instruction fetch |
| 05h     | AdES     | Address error, Data store |
| 06h     | IBE      | Bus error on Instruction fetch |
| 07h     | DBE      | Bus error on Data load/store |
| 08h     | Sys      | Generated unconditionally by syscall instruction |
| 09h     | Bp       | Breakpoint - break instruction |
| 0Ah     | RI       | Reserved instruction |
| 0Bh     | CpU      | Coprocessor unusable |
| 0Ch     | Ovf      | Arithmetic overflow |
| 0Dh-1Fh |          | Not used    |

The address errors occur when attempting to read outside of KUseg in user mode
and when the address is misaligned. (See also: Bad Address register)

#### cop0r12 - SR - System status register (R/W)
The core is LSI's CW33300, not a stock R3000, and its COP0 differs from the
R3000's. LSI's "L64360" datasheet, which uses the same core, is the closest
reference; generic R3000 manuals describe bits this core does not have.

| Bits  | Name | Read | Function |
|-------|------|------|----------|
| 0     | IEc  | R/W  | Current Interrupt Enable (0=Disable, 1=Enable) |
| 1     | KUc  | R/W  | Current Kernel/User Mode (0=Kernel, 1=User) |
| 2     | IEp  | R/W  | Previous Interrupt Enable |
| 3     | KUp  | R/W  | Previous Kernel/User Mode |
| 4     | IEo  | R/W  | Old Interrupt Enable |
| 5     | KUo  | R/W  | Old Kernel/User Mode |
| 6-7   | -    | 0    | Not used |
| 8-9   | Im   | R/W  | Software interrupt mask, for CAUSE bits 8-9 |
| 10    | Im   | R/W  | Interrupt controller mask, for CAUSE bit 10 |
| 11-15 | Im   | R/W  | No effect, nothing connected |
| 16    | IsC  | R/W  | Isolate Cache (0=No, 1=Isolate) |
| 17    | SwC  | R/W  | No effect |
| 18    | PZ   | R/W  | No effect |
| 19    | CM   | R/W  | No effect, holds the last value written |
| 20    | PE   | 0    | Not used |
| 21    | TS   | 0    | Not used |
| 22    | BEV  | R/W  | Exception vectors (0=RAM/KSEG0, 1=ROM/KSEG1) |
| 23-27 | -    | 0    | Not used |
| 28    | CU0  | R/W  | COP0 Enable in User Mode (Kernel Mode always) |
| 29    | CU1  | R/W  | COP1 Enable (there is no COP1) |
| 30    | CU2  | R/W  | COP2 Enable (GTE) |
| 31    | CU3  | R/W  | COP3 Enable (there is no COP3) |

Bits marked 0 read back 0 after writing 1. No bit reads back 1 after writing 0.

- IEc..KUo: rfe pops IEp/KUp into IEc/KUc and IEo/KUo into IEp/KUp, and
  leaves IEo/KUo unchanged. In user mode, loads and instruction fetches outside
  KUSEG raise AdEL, and mfc0, mtc0 and rfe need CU0. COP0 opcodes that do
  nothing don't cause an exception there either, whatever CU0 is.
- Im (bits 8-9): with IEc set, writing 1 to a CAUSE bit whose mask bit is set
  raises an interrupt immediately. With the mask bit clear, the CAUSE bit stays
  set and fires once the mask bit (and IEc) is set.
- Im (bits 10-15): see [Interrupt lines](#interrupt-lines) below.
- IsC: when isolated, all load and store operations are targeted to the cache
  instead of main memory. Which cache is accessed depends on the BCC register
  (FFFE0130h): with TAG+IS1, stores go to i-cache tag memory; with IS1 only,
  stores go to i-cache code words. An isolated load returns the contents of the
  cache line selected by the address, without comparing the line's tag. Only
  address bits 11-2 select the word, so any address works, and an isolated
  access never raises a bus error, even at an address that does with IsC clear.
  An isolated load or store to RAM takes no longer than a nop. Set IsC from code
  in KSEG1: in code that runs from the i-cache, the CPU gets through the first
  cache line it enters after the mtc0, and hangs on entering the second one.
  Halfword and byte stores write the whole register. Isolated loads never read
  the scratchpad; stores to it are covered in
  [BCC](../system/memorycontrol.md#fffe0130h-bcc-biucache-configuration-register-rw).
  (Used by PSX Kernel, in combination with Port FFFE0130h)
- SwC (bit 17): holds what is written. IsC+SwC behaves the same as IsC alone
  for both TAG and code word reads/writes. (Not used by PSX Kernel)
- PZ: no effect on loads and stores.
- CM (bit 19): holds what is written. Isolated loads leave it unchanged,
  whether or not the tag matches.
- BEV: with BEV set, exceptions no longer reach 80000080h (see Exception
  Vectors below).
- Bit 25: writing it does not affect user mode byte and halfword accesses.
- CU1, CU3: with the bit clear, every COP1 (or COP3) opcode causes a
  Coprocessor Unusable Exception (excode=0Bh, CE=1 or 3), in kernel mode too.
  With the bit set they don't cause an exception, reads return garbage and
  stores write garbage.
- CU2: with CU2=0, COP2 opcodes cause a Coprocessor Unusable Exception (CE=2).

#### Interrupt lines
The R3000 has two software and six hardware interrupt lines, and IM and IP
keep the meaning the R3000 manual gives them, one mask bit per line. On the PSX
only hardware line 0 (IP/IM bit 10) is connected. It carries the output of the
interrupt controller, (I\_STAT AND I\_MASK) != 0, which ORs all eleven
[interrupt sources](../system/interrupts.md) into that one line. IP11-15 are
never driven.<br/>
A handler reads I\_STAT to find the source. Devices are masked in I\_MASK, and
IM10 is the master gate for all of them. Acknowledging in I\_STAT drops IP10 at
once, because CAUSE holds no latch for it.<br/>

![Interrupt requests from I_STAT to the CPU exception](../system/diagrams/interrupt-chain.svg)

#### cop0r14 - EPC - Return Address from Trap (R)
```
  0-31  Return Address from Exception
```
This register points to the address at which an exception occurred, unless BD in CAUSE is set, in which case EPC is set to the address of the exception - 4.<br/>
Interrupts should always return to EPC+0, regardless of the BD flag. That way,
if BD=1, the branch gets executed again. That's required because EPC stores only
the current program counter, but not additionally the branch destination
address.<br/>
Other exceptions may require handling BD. In simple cases, when BD=0, the
exception handler may return to EPC+0 (retry execution of the opcode), or to
EPC+4 (skip the opcode that caused the exception).<br/>
Note that jumps to faulty memory locations are executed without exception, but
will trigger address errors and bus errors at the target location. EPC then
points to the faulty address, not to the opcode that has jumped to that address.
In case of address errors, the same applies to BadAddr.<br/>
If there is another branch in the delay slot of that jump, then the failed fetch is
the delay slot of the second branch: BD is set, and EPC points to that branch instead.<br/>

#### Interrupts vs GTE Commands
If an interrupt occurs "on" a GTE command (cop2cmd), then the GTE command is
executed, but the return address in EPC still points to the GTE command. If the
exception handler returned to EPC as usual, the GTE command would be executed
twice. In the best case, this would be a waste of clock cycles. In the worst case
it may lead to a faulty result, if the results from the 1st execution are re-used
as incoming parameters in the 2nd execution. To fix the problem, the exception
handler must do:<br/>
```
  if (cause AND 7Ch)=00h                ;if excode=interrupt
   if ([epc] AND FE000000h)=4A000000h   ;and opcode=cop2cmd
    epc=epc+4                           ;then skip that opcode
```
Note: The above exception handling is working only in newer PSX BIOSes. In very
old PSX BIOSes, it is only incompletely implemented. See the "BIOS Patches"
chapter for common workarounds, or write your own exception handler without using
the BIOS.<br/>
The above exception handling won't work in branch delays, where BD gets set to
indicate that EPC was modified. The best workaround is not to use GTE commands in
branch delays.<br/>
Several games are known to rely on this, notably including the Crash Bandicoot trilogy,
Jinx and Spyro the Dragon, all of which will render broken geometry
if running on an emulator which doesn't emulate this,
or if the installed interrupt service routine doesn't account for it.

#### cop0cmd=10h - RFE opcode - Prepare Return from Exception
The RFE opcode moves some bits in cop0r12 (SR): bit2-3 are copied to bit0-1,
and bit4-5 are copied to bit2-3, all other bits (including bit4-5) are left
unchanged.<br/>
The RFE opcode does NOT automatically jump to EPC. Instead, the exception
handler must copy EPC into a register (usually R26 aka K0), and then jump to
that address. Because of branch delays, that would look like so:<br/>
```
  mfc0 $k0, $14      ;get return address from EPC
  sw   $k0, ...      ;save it in memory (if you expect nested exceptions)
  ...                ;whatever (ie. process CAUSE)
  lw   $k0, ...      ;restore from memory (if you expect nested exceptions)
  nop                ;load delay
  jr   $k0           ;jump to $k0 (after executing the next opcode)
   rfe               ;move SR bit4/5 --> bit2/3 --> bit0/1
```
If you expect exceptions to be nested deeply, also push/pop SR. Note that
there's no way to leave all registers intact (ie. above code destroys K0).<br/>

#### cop0r8 - BadVaddr - Bad Virtual Address (R)
Contains the address whose reference caused an exception. Set on any MMU type
of exceptions, on references outside of kuseg (in User mode) and on any
misaligned reference. BadVaddr is updated ONLY by Address errors (Excode 04h
and 05h), all other exceptions (including bus errors) leave BadVaddr unchanged.<br/>

#### Exception Vectors (depending on BEV bit in SR register)
```
  Exception     BEV=0         BEV=1
  Reset         BFC00000h     BFC00000h   (Reset)
  UTLB Miss     80000000h     BFC00100h   (Virtual memory, none such in PSX)
  COP0 Break    80000040h     BFC00140h   (Debug Break)
  General       80000080h     BFC00180h   (General Interrupts & Exceptions)
```
Note: Changing vectors at 800000xxh (kseg0) or 000000xxh (kuseg) does not update
the instruction cache, as stores to RAM never change it. The new opcodes run at
once only if the old ones happen not to be in the cache. So always flush the cache
after changing any opcodes.<br/>
The PSX uses only the BEV=0 vectors (aside from the reset vector, the PSX BIOS
ROM doesn't contain any of the BEV=1 vectors).<br/>

#### Exception Priority
```
  Reset At any time (highest)            ;-reset
  AdEL Memory (Load instruction)         ;\
  AdES Memory (Store instruction)        ; memory (data load/store)
  DBE  Memory (Load or store)            ;/
  MOD  ALU (Data TLB)                    ;\
  TLBL ALU (DTLB Miss)                   ; none such
  TLBS ALU (DTLB Miss)                   ;/
  Ovf  ALU                               ;-overflow
  Int  ALU                               ;-interrupt
  Sys  RD (Instruction Decode)           ;\
  Bp   RD (Instruction Decode)           ;
  RI   RD (Instruction Decode)           ;
  CpU  RD (Instruction Decode)           ;/
  TLBL I-Fetch (ITLB Miss)               ;-none such
  AdEL IVA (Instruction Virtual Address) ;\memory (opcode fetch)
  IBE  RD (end of I-Fetch, lowest)       ;/
```



##   COP0 - Misc
#### cop0r15 - PRID - Processor Revision Identifier (R)
```
  0-7   Revision
  8-15  Implementation
  16-31 Not used
```
For a Playstation with CXD8606CQ CPU, the PRID value is 00000002h.<br/>
It is also 00000002h on SCPH-5501 (CXD8606Q), SCPH-7001 (CXD8606BQ) and SCPH-9002,
and 00000001h on SCPH-1000 and SCPH-1001.<br/>

#### cop0r6 - TAR - Target Address (R)
```
  0-31  Return Address
```
This register is updated when an exception occurs in the delay slot of a jump or
branch (cop0r13.31=1), and the branch is to be taken or is an unconditional jump
(cop0r13.30=1). It then contains the destination address of the jump or branch.

#### cop0r0..r2, cop0r4, cop0r10, cop0r32..r63 - N/A
Registers 0,1,2,4,10 control virtual memory on some MIPS processors (but
there's none such in the PSX), and Registers 32..63 (aka "control registers")
aren't used in any MIPS processors. Trying to read or write any of these registers
causes a Reserved Instruction Exception (excode=0Ah), even in user mode with cop0
disabled, where the existing registers cause a Coprocessor Unusable Exception.<br/>

#### cop0cmd=01h,02h,06h,08h - TLBR,TLBWI,TLBWR,TLBP
The PSX supports only one cop0cmd (cop0cmd=10h aka RFE). Trying to execute the
TLBxx opcodes causes a Reserved Instruction Exception (excode=0Ah).<br/>

#### bc0f/bc0t dest - conditional cop0 jumps
With SR.Bit28=0, these cause a Coprocessor Unusable Exception (excode=0Bh),
even in kernel mode. With SR.Bit28=1, bc0f always jumps and bc0t never does,
see [Coprocessor Branches](#coprocessor-branches).<br/>

#### lwc0/swc0 - coprocessor cop0 load/store
Not supported by the CPU. Trying to execute these opcodes causes a Coprocessor
Unusable Exception (excode=0Bh, ie. unlike above, not 0Ah).<br/>

#### cop0r16-r31 - N/A
These registers do not exist. Trying to read them does not trigger an exception,
and does not change the destination register: mfc0 leaves the old value in it,
which can look like a garbage value from cop0. Writes are ignored.<br/>
Note: These registers can be accessed without causing an exception even in
"User mode with cop0 disabled" (SR.Bit1=1 and SR.Bit28=0). Accessing any other
existing cop0 register in that state, or executing the rfe opcode, causes a
Coprocessor Unusable Exception (excode=0Bh).<br/>



##   COP0 - Debug Registers
"Normal" R30xx CPUs like IDT's R3041 and R3051 don't have similar debug
registers, however they are described in LSI's "L64360" datasheet, chapter 14,
and in their LR33300/LR33310 datasheet, chapter 4.

#### cop0r7 - DCIC - Debug and Cache Invalidate Control (R/W)
|  Bit  | Mnemonic | Name | Description | R/W |
|-------|----------|------|-------------|-----|
| 0     | DB  | Debug | Automatically set upon Any break | R/W
| 1     | PC  | Program Counter | Automatically set upon BPC Program Counter break | R/W
| 2     | DA  | Data Address | Automatically set upon BDA Data Address break | R/W
| 3     | R   | Read Reference | Automatically set upon BDA Data Read break | R/W
| 4     | W   | Write Reference | Automatically set upon BDA Data Write break | R/W
| 5     | T   | Trace | Automatically set upon Trace break | R/W
| 6-11  |     | Not used | Always zero | R
| 12-13 |     | Discard Stores | 0=Normal, 1..3=CPU stores have no effect (see note) | R/W
| 14-15 |     | Unknown? | | R/W
| 16-22 |     | Not used | Always zero | R
| 23    | DE  | Debug Enable | 0=Disabled, 1=Enable bits 24-31 | R/W
| 24    | PCE | Program Counter Breakpoint Enable | 0=Disabled, 1=Enabled (see BPC, BPCM) | R/W
| 25    | DAE | Data Address Breakpoint Enable | 0=Disabled, 1=Enabled (see BDA, BDAM) | R/W
| 26    | DR  | Data Read Enable | 0=No, 1=Break/when Bit25=1 | R/W
| 27    | DW  | Data Write Enable | 0=No, 1=Break/when Bit25=1 | R/W
| 28    | TE  | Trace Enable | 0=No, 1=Break on branch/jump/call/etc., taken or not | R/W
| 29    | KD  | Kernel Debug Enable | 0=Disabled, 1=Break if the address is in KSEG0/KSEG1 (see note) | R/W
| 30    | UD  | User Debug Enable | 0=Disabled, 1=Break if the address is in KUSEG (see note) | R/W
| 31    | TR  | Trap Enable | 0=Only set status bits, 1=Jump to debug vector | R/W

When a breakpoint address match occurs the PSX jumps to 80000040h, not to
80000080h as for normal exceptions. The Excode value in the CAUSE register is set
to 09h (same as BREAK opcode), and EPC contains the return address, as usual. For
program counter and trace breaks, that is the opcode that has caused the break,
which has not been executed yet. For a program counter break in a delay slot, it
is the branch opcode, with BD set.<br/>
For a data break, EPC points to the load or store. If the program counter break and
the data break are on the same opcode, the program counter break comes first, before
the opcode has run, and the data break follows when the opcode is run again. If the
program counter break is on one of the next three opcodes, the exception for the
load or store (EPC points to it) already has the status bits of both breaks set in
DCIC, although the CPU has not got to the second address. If the handler turns off
only the data break and returns to the load or store, the program counter break hits
again when the CPU gets to its address.<br/>
Note: Bits 29-30 go by the address only, not by the CPU mode: for program counter
breaks the segment of the opcode, for data breaks the segment of the address that is
loaded or stored, wherever the code runs. In user mode, KUSEG addresses still need
UD. An access to KSEG0/KSEG1 from user mode causes an address error and no
break.<br/>
One of the first things to be done in the exception handler is to
disable breakpoints (e.g. if "trace" break is enabled, then it must be
disabled BEFORE jumping from 80000040h to the actual exception handler).

#### cop0r7.bit12-13 - Discard Stores Note
If one or both of these bits are nonzero, then the CPU stores (sb, sh, sw, swl,
swr) have no effect, on RAM (KUSEG, KSEG0 and KSEG1), scratchpad and I/O ports
(tested with DPCR and I\_MASK). There is no exception. swc2 still stores, and
loads and jumps work as usual. The stores do not invalidate the i-cache either.
Bits 14-15 do not have this effect. This is the same on SCPH-1000, SCPH-1001,
SCPH-5501 and SCPH-7001.<br/>
With these bits set, code that uses the stack goes wrong: a function that pushes
ra gets an old value back when it returns. That is probably what older versions
of this document described as a "jump redirection" on jr/jalr. No sequence of a
load and a jump was redirected in the tests.<br/>

#### cop0r5 - BDA - Breakpoint Data Address (R/W)
#### cop0r9 - BDAM - Breakpoint Data Address Mask (R/W)
Break condition is "((addr XOR BDA) AND BDAM)=0".

#### cop0r3 - BPC - Breakpoint Program Counter (R/W)
#### cop0r11 - BPCM - Breakpoint Program Counter Mask (R/W)
Break condition is "((PC XOR BPC) AND BPCM)=0".

#### Note (BREAK Opcode)
Additionally, the BREAK opcode can be used to create further breakpoints by
patching the executable code. The BREAK opcode uses the same Excode value (09h)
in CAUSE register. However, the BREAK opcode jumps to the normal exception
handler at 80000080h (not 80000040h).

#### Note (LibCrypt)
The debug registers are mis-used by the PAL versions of "Legacy of Kain: Soul
Reaver", "CTR: Crash Team Racing", "Dino Crisis" and "Eagle One: Harrier Attack",
by "Gekido" (PAL and US), and maybe also by other games, for storing libcrypt
copy-protection related values. They serve as a "hidden" location for storing data:
BPC bits 0-15 hold the key, BDA counts its bits, and BDAM holds a pointer. DCIC bit
25 is zero, so BDA and BDAM cause no break.<br/>
The program counter break is enabled, with BPC=1F000000h, BPCM=1FFC0000h and
DCIC=E1800000h. It hits when code runs in the first 256 Kbytes of the expansion
ROM region. BPCM leaves out the key bits.<br/>
[CDROM Protection - LibCrypt](../cdr/cdromformat.md#cdrom-protection-libcrypt)

#### Note (Cheat Devices/Expansion ROMs)
The Expansion ROM header supports only Pre-Boot and Post-Boot vectors, but no
Mid-Boot vector. Cheat Devices are often using COP0 breaks for Mid-Boot Hooks,
with one of these settings:

- BPC=BFC06xxxh: break address in ROM, used in older cheat firmwares.
- BPC=80030000h: break address in RAM (aka relocated GUI entrypoint), used in
  later cheat firmwares.

Aside from the Mid-Boot Hook, the Xplorer cheat device is also supporting a
special cheat code that uses the COP0 break feature.
