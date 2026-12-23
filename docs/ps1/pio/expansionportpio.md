#   Expansion Port (PIO)
The Expansion Port can contain ROM, RAM, I/O Ports, etc. For ROM, the first 256
bytes would contain the expansion ROM header.

- For DEV0, the CPU outputs a chip select signal (CPU Pin 98).
- For DEV8, the CPU doesn't produce a chip select signal. The region is intended
  to contain multiple I/O ports, which require an address decoder anyway. That
  address decoder could treat any /RD or /WR with A13=Hi and A23=Hi and A22=Lo
  as access to DEV8. For /WR, A22 may be ignored, assuming that the BIOS is
  read-only.

#### Size/Bus-Width
The BIOS initializes DEV0 to 512Kbyte with 8bit bus, and DEV8 to 128 bytes with
8bit bus. However, the size and data bus-width of these regions can be changed,
see:<br/>
[Memory Control](../system/memorycontrol.md)<br/>
For DEV0, 32bit reads are supported even in 8bit mode (eg. 32bit opcode fetches
are automatically processed as four 8bit reads).<br/>
For DEV8, 16bit and 32bit reads and writes also work in 8bit mode, without an
exception.<br/>

#### DEV0 - Intended to contain ROM
[DEV0 Expansion ROM Header](#dev0-expansion-rom-header)<br/>

#### DEV8 - Intended to contain I/O Ports
[DEV8 Dual Serial Port (for TTY Debug Terminal)](#dev8-dual-serial-port-for-tty-debug-terminal)<br/>
[DEV8 DTL-H2000 I/O Ports](#dev8-dtl-h2000-io-ports)<br/>
[DEV8 Post Registers](#dev8-post-registers)<br/>
[DEV8 Nocash Emulation Expansion](#dev8-nocash-emulation-expansion)<br/>

#### DEV1 - Intended to contain RAM
Not used by retail BIOSes, nor by any known games. Seems to contain 1Mbyte RAM with
16bit databus (ie. 512Kx16) in DTL-H2000, whose BIOS copies code there.<br/>

#### Other Expansions
Aside from the above, the Expansion regions can be used for any purpose.
However, the BIOS reads from the ROM header region and writes to the POST
register. So 1F000000h-1F0000FFh and 1F802041h should be used only if the
hardware isn't disturbed by those accesses.<br/>
Most arcade boards have their custom I/O registers (and sometimes game ROMs)
mapped into the DEV0 and/or DEV8 regions.<br/>

#### Missing Expansion Port
The expansion port is installed only on older PSX boards. Newer PSX boards and
all PSone boards don't have that port. However, the CPU should still output all
expansion signals, and there should be big soldering points on the board, so
it would be easy to upgrade the console.<br/>

#### Latched Address Bus
A0..A23 are latched outputs, so they can be used as general purpose 24bit
outputs, provided that the system bus isn't used for other purposes (such as
/BIOS, /SPU, /CD accesses). A0..A23 are not affected by Main RAM and GPU
addressing, nor by internal I/O ports like Timer and IRQ registers.<br/>



##   DEV0 Expansion ROM Header
#### DEV0 - ROM Header (accessed with 8bit databus setting)
```
  Address  Size Content
  1F000000h 4   Post-Boot Entrypoint (eg. 1F000100h and up)
  1F000004h 2Ch Post-Boot ID ("Licensed by Sony Computer Entertainment Inc.")
  1F000030h 50h Post-Boot TTY Message (must contain at least one 00h byte)
  1F000080h 4   Pre-Boot Entrypoint  (eg. 1F000100h and up)
  1F000084h 2Ch Pre-Boot ID  ("Licensed by Sony Computer Entertainment Inc.")
  1F0000B0h 50h Not used     (should be zero, but may contain code/data/io)
  1F000100h ..  Code, Data, I/O Ports, etc.
```
The entrypoints are called if their corresponding ID strings are present. The
return address to the BIOS is passed in R31, so the expansion ROM may return
control to the BIOS if desired.<br/>
Aside from verifying the IDs, the BIOS also displays a message via TTY, right
before calling the Post-Boot Entrypoint. It consists of "PIO SHELL for
PlayStation(tm)", then the Post-Boot ID string and the message string that
follows it.<br/>
In SCPH-1001 the checks are at BFC0703Ch (Pre-Boot, 1F000084h) and BFC070ACh
(Post-Boot, 1F000004h), comparing against the string at BFC0E288h, and the
entrypoints are called through [1F000080h] at BFC0711Ch and through [1F000000h]
at BFC07148h.<br/>

#### Pre-Boot Function
The Pre-Boot function is called almost immediately after Reset, with only some
Memory Control registers initialized. The BIOS function vectors at A0h, B0h,
and C0h are not yet initialized, so the Pre-Boot function can't use them.<br/>

#### Post-Boot Function
The Post-Boot function gets called while showing the "PS" logo, but before
loading the .EXE file. The BIOS function vectors at A0h, B0h, and C0h are
already installed and can be used by the Post-Boot Function.<br/>
The Post-Boot Function is called only when the "PS" logo is shown. It is not
called if the CDROM drive is empty, or if it contains an Audio CD.<br/>

#### Mid-Boot Hook
One common trick to hook the Kernel after BIOS initialization, but before CDROM
loading, is to use the Pre-Boot handler to set a COP0 opcode fetch hardware
breakpoint at 80030000h. After returning from the Pre-Boot handler, the Kernel
initializes important things like the A0h/B0h/C0h tables. It then breaks again
when starting the GUI code at 80030000h. This trick is used by Action Replay
v2.0 and up.<br/>

#### Note
Expansion ROMs are most commonly used in cheat devices,<br/>
[Cheat Devices](cheatdevices.md)<br/>



##   DEV8 Dual Serial Port (for TTY Debug Terminal)
#### SCN2681 Dual Asynchronous Receiver/Transmitter (DUART)
The PSX/PSone retail BIOS contains some TTY Debug Terminal code. It uses an
external SCN2681 chip, which can be connected to the expansion port.<br/>
Whilst supported by all PSX/PSone retail BIOSes on software side, the only
known PSX hardware with a DUART on the expansion port is Sony's
[DEBUG BOX2](../../dtl/psxdevboardchipsets.md#sony-debug-box2-expansion-port-debug-board)
board. Its address decoders are undumped GALs, so it is unconfirmed whether its
DUART sits at the 1F8020xxh addresses that the BIOS uses.<br/>

#### 1F802023h/Read - RHRA - DUART Rx Holding Register A (FIFO) (R)
#### 1F80202Bh/Read - RHRB - DUART Rx Holding Register B (FIFO) (R)
#### 1F802023h/Write - THRA - DUART Tx Holding Register A (W)
#### 1F80202Bh/Write - THRB - DUART Tx Holding Register B (W)
```
  7-0  Data (aka Character)
```
The hardware can hold the following number of characters per channel:<br/>

- Tx: max 2 characters, 1 in the THR register and one currently processed in the
  Tx Shift Register.
- Rx: max 4 characters, 3 in the RHR FIFO plus one in the Rx Shift Register.

When receiving a 5th character, the "old newest" value in the Rx Shift Register
is lost, and the overrun flag is set.<br/>

#### 1F802020h/FirstAccess - MR1A - DUART Mode Register 1.A (R/W)
#### 1F802028h/FirstAccess - MR1B - DUART Mode Register 1.B (R/W)
```
  7    RxRTS Control       (0=No, 1=Yes)
  6    RxINT Select        (0=RxRDY, 1=FFULL)
  5    Error Mode          (0=Char, 1=Block)
  4-3  Parity Mode   (0=With Parity, 1=Force Parity, 2=No Parity, 3=Multidrop)
  2    Parity Type         (0=Even, 1=Odd)
  1-0  Bits per Character  (0=5bit, 1=6bit, 2=7bit, 3=8bit)
```
Note: In block error mode, block error conditions must be cleared by using the
error reset command (command 4) or a receiver reset (command 2).<br/>

#### 1F802020h/SecondAccess - MR2A - DUART Mode Register 2.A (R/W)
#### 1F802028h/SecondAccess - MR2B - DUART Mode Register 2.B (R/W)
```
  7-6  Channel Mode       (0=Normal, 1=Auto-Echo, 2=Local loop, 3=Remote loop)
  5    TxRTS Control      (0=No, 1=Yes) (when 1 --> OP0=RTSA / OP1=RTSB)
  4    CTS Enable         (0=No, 1=Yes) (when 1 --> IP0=CTSA / IP1=CTSB)
  3-0  Tx Stop Bit Length (00h..0Fh = see below)
```
Stop Bit Lengths:<br/>
```
  0=0.563  1=0.625  2=0.688  3=0.750  4=0.813  5=0.875  6=0.938  7=1.000
  8=1.563  9=1.625  A=1.688  B=1.750  C=1.813  D=1.875  E=1.938  F=2.000
```
Add 0.5 to values shown for 0..7 if channel is programmed for 5 bits/char.<br/>

#### 1F802021h/Write - CSRA - DUART Clock Select Register A (W)
#### 1F802029h/Write - CSRB - DUART Clock Select Register B (W)
```
  7-4  Rx Clock Select  (0..0Ch=See Table, 0Dh=Timer, 0Eh=16xIP, 0Fh=1xIP)
  3-0  Tx Clock Select  (0..0Ch=See Table, 0Dh=Timer, 0Eh=16xIP, 0Fh=1xIP)
```
The 2681 has some sets of predefined baud rates. ACR.7 selects set1 or set2. In
BRG Test Mode, set3/set4 are used instead of set1/set2. The baud rates for
selections 00h..0Ch are:<br/>
```
  Rate 00h  01h 02h   03h   04h   05h   06h    07h  08h   09h  0Ah   0Bh  0Ch
  Set1 50   110 134.5 200   300   600   1200   1050 2400  4800 7200  9600 38400
  Set2 75   110 134.5 150   300   600   1200   2000 2400  4800 1800  9600 19200
  Set3 4800 880 1076  19200 28800 57600 115200 1050 57600 4800 57600 9600 38400
  Set4 7200 880 1076  14400 28800 57600 115200 2000 57600 4800 14400 9600 19200
```
Selections 0Eh/0Fh are using an external clock source (derived from
IP3,IP4,IP5,IP6 pins; for TxA,RxA,TxB,RxB respectively).<br/>

#### 1F802022h/Write - CRA - DUART Command Register A (W)
#### 1F80202Ah/Write - CRB - DUART Command Register B (W)
```
  7    Not used    (should be 0)
  6-4  Miscellaneous Commands (0..7 = see below)
  3    Disable Tx  (0=No change, 1=Disable)
  2    Enable Tx   (0=No change, 1=Enable) ;Don't use with Command 3 (Reset Tx)
  1    Disable Rx  (0=No change, 1=Disable)
  0    Enable Rx   (0=No change, 1=Enable) ;Don't use with Command 2 (Reset Rx)
```
The command values for CRA (or CRB) are:<br/>
```
  0 No command          ;no effect
  1 Reset MR pointer    ;force "FirstAccess" state for MR1A (or MR1B) access
  2 Reset receiver      ;reset RxA (or RxB) registers, disable Rx, flush Fifo
  3 Reset transmitter   ;reset TxA (or TxB) registers
  4 Reset Error Flags           ;reset SRA.7-4 (or SRB.7-4) to zero
  5 Reset Break-Change IRQ Flag ;reset ISR.2 (or ISR.6) to zero
  6 Start break  ;after current char, pause Tx with TxDA=Low (or TxDB=Low)
  7 Stop break   ;output one High bit, then continue Tx (ie. undo pause)
```
Access to the upper four bits of the command register should be separated by 3
edges of the X1 clock. A disabled transmitter cannot be loaded.<br/>

#### 1F802025h/Read - ISR - DUART Interrupt Status Register (R)
#### 1F802025h/Write - IMR - DUART Interrupt Mask Register (W)
```
  7    Input Port Change   (0=No, 1=Yes) (Ack via reading IPCR) ;see ACR.3-0
  6    Break Change B      (0=No, 1=Yes) (Ack via CRB/Command5)
  5    RxRDYB/FFULLB       (0=No, 1=Yes) (Ack via reading data) ;see MR1B.6
  4    THRB Empty (TxRDYB) (0=No, 1=Yes) (Ack via writing data) ;same as SRB.2
  3    Counter Ready       (0=No, 1=Yes) (Ack via CT_STOP)
  2    Break Change A      (0=No, 1=Yes) (Ack via CRA/Command5)
  1    RxRDYA/FFULLA       (0=No, 1=Yes) (Ack via reading data) ;see MR1A.6
  0    THRA Empty (TxRDYA) (0=No, 1=Yes) (Ack via writing data) ;same as SRA.2
```

#### 1F802021h/Read - SRA - DUART Status Register A (R)
#### 1F802029h/Read - SRB - DUART Status Register B (R)
```
  7    Rx Received Break*        (0=No, 1=Yes) ;received 00h without stop bit
  6    Rx Framing Error*         (0=No, 1=Yes) ;received data without stop bit
  5    Rx Parity Error*          (0=No, 1=Yes) ;received data with bad parity
  4    Rx Overrun Error          (0=No, 1=Yes) ;Rx FIFO full + RxShiftReg full
  3    Tx Underrun  (TxEMT)      (0=No, 1=Yes) ;both TxShiftReg and THR empty
  2    Tx THR Empty (TxRDY)      (0=No, 1=Yes) ;same as ISR.0 / ISR.4
  1    Rx FIFO Full (FFULL)      (0=No, 1=Yes) ;set upon 3 or more characters
  0    Rx FIFO Not Empty (RxRDY) (0=No, 1=Yes) ;set upon 1 or more characters
```
Bit7-5 are appended to the corresponding data character in the receive FIFO. A
read of the status provides these bits (7:5) from the top of the FIFO together
with bits (4:0). These bits are cleared by a "reset error status" command. In
character mode they are discarded when the corresponding data character is read
from the FIFO. In block error mode, block error conditions must be cleared by
using the error reset command (command 4x) or a receiver reset.<br/>

#### 1F802024h/Write - ACR - DUART Aux. Control Register (W)
```
  7    Select Baud Rate Generator (BRG) Set   (0=Set1/Set3, 1=Set2/Set4)
  6-4  Counter/Timer Mode and Source          (see below)
  3-0  IP3..IP0 Change Interrupt Enable Flags (0=Off, 1=On)
```
Counter/Timer Mode and Clock Source Settings:<br/>
```
  Num  Mode      Clock Source
  0h   Counter   External (IP2)
  1h   Counter   TxCA - 1x clock of Channel A transmitter
  2h   Counter   TxCB - 1x clock of Channel B transmitter
  3h   Counter   Crystal or external clock (x1/CLK) divided by 16
  4h   Timer     External (IP2)
  5h   Timer     External (IP2) divided by 16
  6h   Timer     Crystal or external clock (x1/CLK)
  7h   Timer     Crystal or external clock (x1/CLK) divided by 16
```
In Counter Mode, the Counter Ready flag is set on any underflow, and the
counter wraps to FFFFh and keeps running (but may get stopped by software).<br/>
In Timer Mode, automatic reload occurs on any underflow. The counter flag, which
can be output to OP3, is toggled on any underflow. Unlike in Counter Mode, the
Counter Ready flag is set only on each 2nd underflow.<br/>

#### 1F802024h/Read - IPCR - DUART Input Port Change Register (R)
```
  7-4  IP3..IP0 Change Occurred Flags (0=No, 1=Yes)    ;auto reset after read
  3-0  Current IP3-IP0 Input states  (0=Low, 1=High)  ;Same as IP.3-0
```
Reading from this register automatically resets IPCR.7-4 and ISR.7.<br/>

#### 1F80202Dh/Read - IP - DUART Input Port (R)
```
  7    Not used (always 1)
  6-0  Current IP6-IP0 Input states (0=Low, 1=High)  ;LSBs = Same as IPCR.3-0
```
IP0-6 can be used as general purpose inputs, or for the following special purposes:<br/>
```
  IP6 External RxB Clock     ;see CSRB.7-4
  IP5 External TxB Clock     ;see CSRB.3-0
  IP4 External RxA Clock     ;see CSRA.7-4
  IP3 External TxA Clock     ;see CSRA.3-0
  IP2 External Timer Input   ;see AUX.6-4
  IP1 Clear to Send B (CTSB) ;see MR2B.5
  IP0 Clear to Send A (CTSA) ;see MR2A.5
```
Note: The 24pin chip doesn't have any inputs, the 28pin chip has only one input
(IP2), the 40pin/44pin chips have seven inputs (IP0-IP6).<br/>

#### 1F80202Eh/Write - DUART Set Output Port Bits Command (Set means Out=LOW)
#### 1F80202Fh/Write - DUART Reset Output Port Bits Command (Reset means Out=HIGH)
```
  7-0  Change "OPR" OP7-OP0 Output states (0=No change, 1=Set/Reset)
```
Note: The 24pin chip doesn't have any outputs, the 28pin chip has only two
outputs (OP0,OP1), the 40pin/44pin chips have eight outputs (OP0-OP7).<br/>

#### 1F80202Dh/Write - OPCR - DUART Output Port Configuration Register (W)
```
  7    OP7      (0=OPR.7, 1=TxRDYB)
  6    OP6      (0=OPR.6, 1=TxRDYA)
  5    OP5      (0=OPR.5, 1=RxRDY/FFULLB)
  4    OP4      (0=OPR.4, 1=RxRDY/FFULLA)
  3-2  OP3      (0=OPR.3, 1=Clock/Timer Output, 2=TxCB(1x), 3=RxCB(1x))
  1-0  OP2      (0=OPR.2, 1=TxCA(16x), 2=TxCA(1x), 3=RxCA(1x))
```
Additionally, the OP0 and OP1 outputs are controlled via MR2A.5 and MR2B.5.<br/>

#### 1F802022h/Read - - DUART Toggle Baud Rate Generator Test Mode (Read=Strobe)
#### 1F80202Ah/Read - - DUART Toggle 1X/16X Test Mode (Read=Strobe)
```
  7-0  Not used (just issue a dummy-read to toggle the test mode on/off)
```
BRG Test switches between Baud Rate Set1/Set2 and Set3/Set4.<br/>
1X/16X Test switches all transmitters and receivers to 1x clock mode, and
connects the output ports to some internal nodes.<br/>

#### 1F80202Eh/Read - CT\_START - DUART Start Counter Command (Read=Strobe)
#### 1F80202Fh/Read - CT\_STOP - DUART Stop Counter Command (Read=Strobe)
```
  7-0  Not used (just issue a dummy-read to strobe start/stop command)
```
Start: Forces reload (copies CTLR/CTUR to CTL/CTU), and starts the timer.<br/>
Stop-in-Counter-Mode: Resets ISR.3, and stops the timer.<br/>
Stop-in-Timer-Mode: Resets ISR.3, but doesn't stop the timer.<br/>

#### 1F802026h/Read - CTU - DUART Counter/Timer Current Value, Upper/Bit15-8 (R)
#### 1F802027h/Read - CTL - DUART Counter/Timer Current Value, Lower/Bit7-0 (R)
#### 1F802026h/Write - CTUR - DUART Counter/Timer Reload Value, Upper/Bit15-8 (W)
#### 1F802027h/Write - CTLR - DUART Counter/Timer Reload Value, Lower/Bit7-0 (W)
The CTLR/CTUR reload value is copied to CTL/CTU upon Start Counter Command. In
Timer mode (not in Counter mode), it is additionally copied automatically when
the timer underflows.<br/>

#### 1F80202Ch - N/A - DUART Reserved Register (neither R nor W)
Reserved.<br/>

#### Chip versions
The SCN2681 is manufactured with 24..44 pins, the differences are:<br/>
```
  24pin basic cut-down version          ;without IP0-1/OP0-1 = without CTS/RTS
  28pin additional IP2,OP0,OP1,X2       ;without IP0-1 = without CTS
  40pin additional IP0-IP6,OP0-OP7,X2   ;full version
  44pin same as 40pin with four NC pins ;full version (SMD)
```
The DEBUG BOX2 board uses the 40pin version (SCN2681AC1N40).<br/>
Note: The Motorola MC2681 should be the same as the Philips/Signetics 2681. The
MC68681 is mostly the same, but has a 68000 bus interface, an interrupt vector
register at address Ch (reserved on the 2681), and no IP6 input.<br/>

#### Notes
It is unknown if the Interrupt signal is connected to the PSX. There seems to be
no spare IRQ for it, though it might share an IRQ with some other
hardware.<br/>
The BIOS driver supports both channels (device "tty", minor 0=Channel A,
1=Channel B), std\_io uses one of them:<br/>
[BIOS TTY Console (std_io)](../kernelbios/tty-console-std-io.md#tty-console-std_io)<br/>
Aside from the external DUART, the PSX additionally contains an internal UART,<br/>
[Serial Interfaces (SIO)](../sio/serialinterfacessio.md)<br/>
The DTL-H2000 devboard uses a non-serial "ATCONS" channel for TTY,<br/>
[DEV8 DTL-H2000 I/O Ports](#dev8-dtl-h2000-io-ports)<br/>

#### BIOS DUART driver
The retail BIOS driver ("tty(s2681)") is polled, and does no detection. Addresses
are for SCPH-1001 (v2.2), the SCPH-7001 (v4.1) kernel has the same code at the
same addresses:<br/>
```
  BFC0E530h  DUART base address (1F802020h), Channel B at base+8
  BFC0E59Ch  Device descriptor "tty", flags 3 ("CONSOLE")
  BFC0D4CCh  A(98h) AddDuartTtyDevice
  BFC0C890h  Init:  ACR=80h (baud set 2), OPCR=00h, IMR=00h (no IRQs),
                    CRA/CRB=0Ah,20h,30h,40h,50h
  BFC0C9CCh  Open:  POST=0Ch, CR=0Ah,20h,30h,40h,50h,05h, then 9600 baud
  BFC0CD80h  Baud:  CSR=BBh (9600), CR=10h, MR1=93h, MR2=07h (0Fh at 110 baud),
                    then writes 01h to 1F80202Eh (Set Output Port Bit OP0)
  BFC0D11Ch  Read:  polls SR bit0, data from RHR; on SR bit6/7 (framing/break)
                    it steps to the next rate of 110..19200 baud and prints
                    "%s baud rate set to %d"
  BFC0D34Ch  Write: polls SR bit2, then writes THR
  BFC0CC68h  Ioctl: 6602h, 7401h, 7402h, 7403h (else error 22)
```
The input port (IP, IPCR) is never read, and OP0 is the only output port bit
the BIOS touches.<br/>
The device is installed only when [A000B9B0h]=1 (see
[KernelRedirect](../kernelbios/tty-console-std-io.md#c1bh-kernelredirectttyflag-ps2-ttyflag1-causes-systemerror)),
and the boot code clears that flag right after the Pre-Boot hook returns
(BFC06F14h), so on an unpatched BIOS the DUART stays unused.<br/>



##   DEV8 DTL-H2000 I/O Ports
The DTL-H2000 contains extended 8Mbyte Main RAM (instead of normal 2Mbyte),
plus additional 1MByte RAM in Expansion Area at 1FA00000h, plus some I/O ports
at 1F8020xxh:<br/>

#### 1F802000h - DTL-H2000: DEV8:  - ATCONS STAT (R)
```
  0    Atcons RX Word Avail    (0=None, 1=Yes)   ;16bit word readable at 1F802004h
  1    Unknown/unused
  2    Atcons TX Word Ready    (0=Busy, 1=Ready) ;can write 16bit word at 1F802004h
  3    TTY/Atcons TX Ready     (0=Busy, 1=Ready) ;can write 8bit byte at 1F802002h
  4    TTY/Atcons RX Available (0=None, 1=Yes)   ;8bit byte readable at 1F802002h
  5-6  Unknown/unused
  7    Unknown (reads as 1 on a DTL-H2700)
```
There are two parallel data channels: an 8bit channel at 1F802002h (status bits
3/4) and a 16bit channel at 1F802004h (status bits 0/2). The console TTY uses the
8bit channel; the DECI debug protocol uses the 8bit channel for the connect
handshake and result codes, and the 16bit channel for command and bulk data
words (see [DTL-H2000 devboard protocol](../../dtl/psxdevboardprotocol.md)).

#### 1F802002h - DTL-H2000: DEV8:  - ATCONS DATA (R and W)
```
  0-7  TTY/Atcons RX/TX Data
```
TTY channel for message output (TX) and debug console keyboard input (RX). The
DTL-H2000 uses this "ATCONS" channel instead of the DUART used in retail console
BIOSes. "CONS" seems to refer to "Console". "AT" might refer to PC/AT, or to
something else.<br/>

#### 1F802004h - DTL-H2000: DEV8:  - ATCONS DATA16 (R and W)
```
  0-15 Atcons 16bit RX/TX Data Word
```
16bit data channel, parallel to the 8bit channel at 1F802002h. Handshake via
1F802000h bit0 (RX word available) and bit2 (TX word ready). The DECI debug
protocol moves command headers and bulk data (memory blocks, register frames)
through this register, reading words with LHU and writing them with SH. The 8bit
channel at 1F802002h carries the connect byte and the single-byte result codes.

#### 1F802030h - DTL-H2000: Secondary IRQ10 Controller (IRQ Flags)
This register expands IRQ10 (Lightgun) to more than one IRQ source. The enable
bit for bit 0 is in 1F802032h. No enable bit is known for Lightguns. Bits 0 and 5
were measured on a DTL-H2700, which has the same port.<br/>
```
  0    Atcons RX IRQ (write: 0=No change, 1=Acknowledge) (read: 0=None, 1=IRQ)
       (set by each byte received at 1F802002h, even if disabled in 1F802032h;
       stays set until acknowledged, bit5 does not clear it)
  1    Lightgun IRQ (write: 0=No change, 1=Acknowledge) (read: 0=None, 1=IRQ)
  2-3  Unknown/unused (write: 0=Normal)
  4     ... acknowledged at 1FA00B04h, otherwise unused
  5    Atcons RX consume (write: 1=Release the byte at 1F802002h, this clears
       1F802000h bit4)
  6-7  Unknown/unused (write: 0=Normal)
  8-31 Not used by DTL-H2000 BIOS (but Lightgun games write 0 to these bits)
```
Retail games that support IRQ10-based "Konami" Lightguns contain code for
detecting and accessing port 1F802030h. The detection examines a value in the
BIOS ROM:<br/>
```
  IF [BFC00104h]=00002000h then Port 1F802030h does exist     (DTL-H2000)
  IF [BFC00104h]=00002500h then Port 1F802030h does NOT exist
  IF [BFC00104h]=00000003h then Port 1F802030h does NOT exist (default)
  IF [BFC00104h]= <other>  then the games assume it does NOT exist
```
The DTL-H2700 has 00002702h there, although it does have the port.<br/>
Normal consoles don't include Port 1F802030h. On them, IRQ10 is wired directly to
the controller port, and the value at [BFC00104h] is always 00000003h.
Accordingly, one cannot upgrade the console just by plugging a Secondary IRQ10
controller into the expansion port. Instead, one would need to insert the
controller between the CPU and controller plug, and to install a BIOS with
[BFC00104h]=00002000h.<br/>
The DTL-H2000 BIOS accesses 1F802030h with 8bit load/store opcodes. However, the
Lightgun games use 32bit load/store, which theoretically overlaps port
1F802032h. Maybe the memory system ignores the upper bits.<br/>

#### 1F802032h - DTL-H2000: DEV8:  - IRQ enable
Measured on a DTL-H2700:<br/>
```
  0    Enable IRQ10 for 1F802030h bit0 (0=Disable, 1=Enable)
  1    Unknown (reads as 0 after writing 1)
  2    Unknown (reads back as written)
  3    Unknown (reads as 0 after writing 1)
  4    Written by the BIOS after TTY bytes, reads as 0, no effect found
  5-7  Unknown (reads as 0 after writing 1)
```

#### 1F802040h - DTL-H2000: DEV8: 1-byte - DIP Switch?
```
  0-7  DIP Value (00h..FFh, but should be usually 00h..02h)
```
This register selects the DTL-H2000 boot mode. It is called "DIP Switch"
register, although the DTL-H2000 boards don't seem to contain any such DIP
Switches. Instead, it's probably configured via some I/O ports on the PC side.
Possible values are:<br/>
```
  DIP=0 --> .. long delay before TTY?   with "PSX>" prompt, throws CDROM cmds
  DIP=1 --> .. long delay before TTY?   no "PSX>" prompt           PSY-Q?
  DIP=2 --> .. instant TTY?             with "PSX>" prompt
  DIP=3 --> Lockup
  DIP=04h..FFh --> Lockup with POST=04h..FFh
```

#### 1F802042h - DTL-H2000: DEV8: POST/LED (R/W)
```
  0-7 Post/LED value
```
8bit wide, otherwise same as POST 1F802041h on retail consoles.<br/>



##   DEV8 Post Registers
#### 1F802041h - POST - External 7-segment Display (W)
```
  0-3  Current Boot Status (00h..0Fh)
  4-7  Not used by BIOS    (always set to 0)
```
During boot, the BIOS writes 0Fh, 0Eh, and then 01h..09h to this register. An external
7 segment display can use them to show the current boot status, much the same as
Port 80h used in PC BIOSes.<br/>
In SCPH-1001 the writes go through:<br/>

- BFC01A60h, for the boot code values 01h..09h, 0Eh, 0Fh, and for the values
  0Ah+channel, 0Bh and 0Ch that the DUART driver writes.
- The kernel copy at RAM 00004360h (ROM BFC13E60h), for the values 01h..06h
  around device installation.

#### 1F802070h - POST2 - Unknown? (W) - PS2
Might be a configuration port, or it's another POST register (which is used
prior to writing the normal POST bytes to 1FA00000h).<br/>
The first write to 1F802070h is 32bit, all further writes seem to be 8bit.<br/>

#### 1FA00000h - POST3 - External 7-segment Display (W) - PS2
Similar to POST, but PS2 BIOS uses this address.<br/>

##   DEV8 Nocash Emulation Expansion
#### 1F802060h Emu-Expansion ID1 "E" (R)
#### 1F802061h Emu-Expansion ID2 "X" (R)
#### 1F802062h Emu-Expansion ID3 "P" (R)
#### 1F802063h Emu-Expansion Version (01h) (R)
Contains ID and Version.<br/>

#### 1F802064h Emu-Expansion Enable1 "O" (R/W)
#### 1F802065h Emu-Expansion Enable2 "N" (R/W)
Activates the Halt and Turbo Registers (when set to "ON").<br/>

#### 1F802066h Emu-Expansion Halt (R)
When enabled (see above), doing an 8bit read from this address stops the CPU
emulation unless/until an Interrupt occurs (when "CAUSE AND SR AND FF00h"
becomes nonzero). Can be used to reduce power consumption, and to make the
emulation faster.<br/>

#### 1F802067h Emu-Expansion Turbo Mode Flags (R/W)
When enabled (see above), writing to this register activates/deactivates
"turbo" mode, which is causing new data to arrive immediately after
acknowledging the previous interrupt.<br/>
```
  0   CDROM Turbo       (0=Normal, 1=Turbo)
  1   Memory Card Turbo (0=Normal, 1=Turbo)
  2   Controller Turbo  (0=Normal, 1=Turbo)
  3-7 Reserved (must be zero)
```

##   DEV8 PCSX-Redux Emulation Expansion
PCSX-Redux contains some specific hardware registers for the purpose of testing and debugging.
They are located past the 1F802080h address, which means that accessing them on the real
hardware will cause an exception, unless the [1F80101Ch register](../system/memorycontrol.md#1f80101ch-dev8-delaysize-usually-00070777h-128-bytes-8bit-bus) maps
at least 256 bytes (size field 8 or more).

#### 1F802080h 4 Redux-Expansion ID "PCSX" (R)
Identification string. Use this to query that your binary is running under PCSX-Redux.

#### 1F802080h 1 Redux-Expansion Console putchar (W)
Adds this character to the console output. This is an easier way to write to the console than using the BIOS.

This port is also available on Duckstation.

#### 1F802081h 1 Redux-Expansion Debug break (W)
Causes a debug breakpoint to be triggered. PCSX-Redux will pause and the user will be alerted of a software breakpoint.

#### 1F802082h 1 Redux-Expansion Exit code (W)
Sets the exit code for the program. When in test mode, PCSX-Redux will exit with this code.

#### 1F802084h 4 Redux-Expansion Notification message pointer (W)
Displays a pop-up message to the user with the specified string.

See [PCSX-Redux's documentation](https://pcsx-redux.consoledev.net/mips_api/) for more details and examples.
