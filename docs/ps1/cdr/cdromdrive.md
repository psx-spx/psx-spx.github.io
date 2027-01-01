#   CDROM Drive
#### Playstation CDROM I/O Ports
[CDROM Drive Overview](cdromdrive-overview.md)<br/>
[CDROM Controller I/O Ports](#cdrom-controller-io-ports)<br/>

#### Playstation CDROM Commands
[CDROM Controller Command Summary](#cdrom-controller-command-summary)<br/>
[CDROM - Control Commands](#cdrom-control-commands)<br/>
[CDROM - Seek Commands](#cdrom-seek-commands)<br/>
[CDROM - Read Commands](#cdrom-read-commands)<br/>
[CDROM - Status Commands](#cdrom-status-commands)<br/>
[CDROM - CD Audio Commands](#cdrom-cd-audio-commands)<br/>
[CDROM - Test Commands](#cdrom-test-commands)<br/>
[CDROM - Secret Unlock Commands](#cdrom-secret-unlock-commands)<br/>
[CDROM - Video CD Commands](#cdrom-video-cd-commands)<br/>
[CDROM - Mainloop/Responses](#cdrom-mainloopresponses)<br/>
[CDROM - Response Timings](#cdrom-response-timings)<br/>
[CDROM - Response/Data Queueing](#cdrom-responsedata-queueing)<br/>

#### General CDROM Disk Format
[CDROM Format](cdromformat.md)<br/>
[CDROM File Formats](cdromfileformats/index.md)<br/>
[CDROM Video CDs (VCD)](cdromvideocdsvcd.md)<br/>

#### Playstation CDROM Coprocessor
[CDROM Internal Info on PSX CDROM Controller](cdrominternalinfoonpsxcdromcontroller.md)<br/>



##   CDROM Controller I/O Ports
The CD-ROM drive is made up of several chips. The CPU only has direct access to
the sector buffer/decoder chip's "host" interface, which provides mailboxes to
communicate with the drive's microcontroller, a data port for reading sectors
and audio configuration registers. The interface is bank switched and consists
of four banks of four 8-bit registers each.

The following registers are available when reading:

| Bank | `0x1f801800`                              | `0x1f801801`                                  | `0x1f801802`                                  | `0x1f801803`                                        |
| ---: | :---------------------------------------- | :-------------------------------------------- | :-------------------------------------------- | :-------------------------------------------------- |
| 0, 2 | [`HSTS`](#0x1f801800-read-all-banks-hsts) | [`RESULT`](#0x1f801801-read-all-banks-result) | [`RDDATA`](#0x1f801802-read-all-banks-rddata) | [`HINTMSK`](#0x1f801803-read-banks-0-and-2-hintmsk) |
| 1, 3 | [`HSTS`](#0x1f801800-read-all-banks-hsts) | [`RESULT`](#0x1f801801-read-all-banks-result) | [`RDDATA`](#0x1f801802-read-all-banks-rddata) | [`HINTSTS`](#0x1f801803-read-banks-1-and-3-hintsts) |

The following registers are available when writing:

| Bank | `0x1f801800`                                     | `0x1f801801`                                       | `0x1f801802`                                       | `0x1f801803`                                       |
| ---: | :----------------------------------------------- | :------------------------------------------------- | :------------------------------------------------- | :------------------------------------------------- |
|    0 | [`ADDRESS`](#0x1f801800-write-all-banks-address) | [`COMMAND`](#0x1f801801-write-bank-0-command)      | [`PARAMETER`](#0x1f801802-write-bank-0-parameter)  | [`HCHPCTL`](#0x1f801803-write-bank-0-hchpctl)      |
|    1 | [`ADDRESS`](#0x1f801800-write-all-banks-address) | [`WRDATA`](#0x1f801801-write-bank-1-wrdata)        | [`HINTMSK`](#0x1f801802-write-bank-1-hintmsk)      | [`HCLRCTL`](#0x1f801803-write-bank-1-hclrctl)      |
|    2 | [`ADDRESS`](#0x1f801800-write-all-banks-address) | [`CI`](#0x1f801801-write-bank-2-ci)                | [`ATV0`](#0x1f801802-write-bank-2-atv0-l-l-volume) | [`ATV1`](#0x1f801803-write-bank-2-atv1-l-r-volume) |
|    3 | [`ADDRESS`](#0x1f801800-write-all-banks-address) | [`ATV2`](#0x1f801801-write-bank-3-atv2-r-r-volume) | [`ATV3`](#0x1f801802-write-bank-3-atv3-r-l-volume) | [`ADPCTL`](#0x1f801803-write-bank-3-adpctl)        |

Official documentation for these registers is available in the "host interface"
section of the CXD1199 decoder's datasheet. Later console revisions use
different decoders, but they all seem to be variants of the CXD1199, merged with
other CD-ROM chips. They are possibly also trimmed down by removing unused
features such as the sound map functionality.

#### Register ownership
Every register is in the decoder, but they are used by different parties:<br/>
```
  Register          Used by
  HSTS.BUSYSTS      set by the decoder on a COMMAND write, cleared by the HC05
  HSTS.RSLRRDY      result FIFO state; the HC05 fills the FIFO
  HSTS (others)     decoder: parameter FIFO, data transfer, ADPCM state
  ADDRESS           decoder only (register bank)
  COMMAND           read by the HC05 on its next pass
  PARAMETER         read by the HC05 when it takes the command
  RESULT            written by the HC05
  HINTSTS bits 0-2  written by the HC05, which also reads them back to see
                    whether the CPU has cleared them
  HINTSTS bits 3-4  decoder only (sound map)
  HINTMSK           decoder only, gates IRQ2 (the HC05 cannot read it)
  HCLRCTL           CLRINT clears the bits written by the HC05; CHPRST resets
                    the decoder and flags the reset to the HC05; the other
                    bits are decoder only
  HCHPCTL           decoder only (sector buffer transfers, sound map)
  RDDATA, WRDATA    decoder only
  CI                decoder only (sound map)
  ATV0..ATV3        decoder only
  ADPCTL            decoder only
```
The Mute and Demute commands do not use ADPCTL. The HC05 sets or clears the
decoder's own CD-DA and ADPCM mute bits, which are separate from ADPMUTE.<br/>


#### `0x1f801800` (read, all banks): `HSTS`
#### `0x1f801800` (write, all banks): `ADDRESS`
```
  0-1 RA       Current register bank (R/W)
  2   ADPBUSY  ADPCM busy            (R, 1=playing XA-ADPCM)
  3   PRMEMPT  Parameter empty       (R, 1=parameter FIFO empty)
  4   PRMWRDY  Parameter write ready (R, 1=parameter FIFO not full)
  5   RSLRRDY  Result read ready     (R, 1=result FIFO not empty)
  6   DRQSTS   Data request          (R, 1=one or more RDDATA reads or WRDATA writes pending)
  7   BUSYSTS  Busy status           (R, 1=command written, not yet acknowledged by the HC05)
```
Writing a value to the low 2 bits of this address changes the bank to said value. 
Likewise, the low 2 bits of this address can be read to get the current bank.

#### `0x1f801801` (write, bank 0): `COMMAND`
```
  0-7  Command Byte
```
Writing to this address stores the command byte in the decoder and sets
BUSYSTS. The HC05 picks it up the next time its main loop reads the decoder
(see [Command path](cdromdrive-overview.md#command-path)), drains the parameter FIFO, processes the
command, pushes any return values into the result FIFO and posts the
acknowledge cause (or the error cause if an error occurs).<br/>
Command/Parameter processing is indicated by BUSYSTS.<br/>
When that bit goes to zero, the response of most commands can be read
immediately. This does not hold for all commands, so it is better to wait for
the IRQ, which seems to come much later, and then read the response.<br/>
If there are any pending cdrom interrupts from a previous command, for example an
acknowledge, clear them before sending a new command. The HC05 does not take a
command while a cause is set in HINTSTS. A command sent early sits in the command
register unhandled, BUSYSTS stays set, and the next command write overwrites it.
See [BUSYSTS flag](#busysts-flag) for what else can happen when commands are sent
too early.<br/>

#### `0x1f801802` (write, bank 0): `PARAMETER`
```
  0-7  Parameter Byte(s) to be used for next Command
```
Before sending a command, write any parameter byte(s) to this address. The FIFO
can hold up to 16 bytes; once full, the decoder will clear the PRMWRDY flag. Do not
write more. A 17th byte sets PRMWRDY again, and after 32 bytes PRMEMPT reads 1 as if
nothing had been written.<br/>
Note: the CXD1199 datasheet incorrectly states the parameter FIFO is 8 bytes
deep, however the longest CD-ROM command has a 13-byte parameter.<br/>

#### `0x1f801803` (write, bank 0): `HCHPCTL`
```
  0-4 -    Reserved                                    (should be 0)
  5   SMEN Sound map (manual XA-ADPCM playback) enable
  6   BFWR Request sector buffer write                 (1=prepare for writes to WRDATA)
  7   BFRD Request sector buffer read                  (1=prepare for reads from RDDATA)
```
Note: in the original nocash documentation, SMEN is described as "Want Command
Start Interrupt on Next Command". This is actually a side effect of the decoder
firing the BFWRDY interrupt, not an intended feature.<br/>

#### `0x1f801802` (read, all banks): `RDDATA`
After ReadS/ReadN commands have generated the data ready cause, software must set
the BFRD flag and then wait until DRQSTS is set. The datablock (disk sector) can
then be read from this register.<br/>
```
  0-7  Data 8bit  (one byte), or alternately,
  0-15 Data 16bit (LSB=First byte, MSB=Second byte)
```
The PSX hardware allows to read 800h-byte or 924h-byte sectors, indexed as
\[000h..7FFh\] or \[000h..923h\]. When software tries to read further bytes, the
PSX repeats the byte at index \[800h-8\] or \[924h-4\] as padding value.<br/>
DRQSTS drops once the last byte of the sector has been read. Setting BFRD again after
that, even without clearing it first, starts the same sector over from index \[000h\].
Setting it again in the middle of a sector has no effect.<br/>
RDDATA can be accessed with 8bit or 16bit reads. For example, a 2048-byte sector
can be read with 2048 load-byte opcodes, with 1024 load halfword opcodes, or,
more conventionally, with a 512 word DMA transfer. The actual CDROM databus is
only 8bits wide, so the CPU's bus interface handles splitting the reads.<br/>

#### `0x1f801801` (read, all banks): `RESULT`
```
  0-7  Response Byte(s) received after sending a Command
```
The result FIFO can hold up to 16 bytes. Most or all responses are less than 16
bytes. The decoder clears RSLRRDY after the last byte of the HC05's response is
read from this register. Reading one byte more sets RSLRRDY again. It then stays set
until 32 bytes have been read past the end of the response.<br/>
When reading further bytes, the buffer is padded with 00h's to the end of the 16
bytes, and then restarts at the first response byte. It keeps returning the same
16 bytes until a new command/response has been sent/received.<br/>

#### `0x1f801803` (read, banks 1 and 3): `HINTSTS`
```
  0-2 INTSTS Interrupt "flags" from HC05
  3   BFEMPT Sound map XA-ADPCM buffer empty       (1=decoder ran out of sectors to play)
  4   BFWRDY Sound map XA-ADPCM buffer write ready (1=decoder is ready for next sector)
  5-7 -      Reserved                              (always 1)
```
Bits 0-2 are supposed to be used as three separate IRQ flags, however the HC05
misuses them as a single 3-bit "interrupt type" value, which always assumes one
of the following values:<br/>
```
  0    -            -     CdlNoIntr       No interrupt pending
  1    Data ready   INT1  CdlDataReady    New sector (ReadN/ReadS) or report packet (Play) available
  2    Complete     INT2  CdlComplete     Command finished processing (some commands, after the acknowledge cause is fired)
  3    Acknowledge  INT3  CdlAcknowledge  Command received and acknowledged (all commands)
  4    End          INT4  CdlDataEnd      Reached end of disc (or end of track if auto-pause enabled)
  5    Error        INT5  CdlDiskError    Command error, read error, license string error or lid opened
  6-7  -
```
The first column is the name used throughout this page. INT1 to INT5 are the
names most emulators use, and the `Cdl` constants are the ones defined in the
official libcd headers.<br/>
The response interrupts are queued. For example, if the first response is an
acknowledge and the second an error, the acknowledge is delivered first. The
error is not delivered until the CPU has cleared the acknowledge. The two causes
are not ORed together to produce 7. BFEMPT and BFWRDY, however, can be ORed with
the lower bits. For example, BFWRDY plus the acknowledge cause (3) gives
13h.<br/>
All interrupts are always fired in response to a command with the exception of
the error cause, which may also be triggered at any time by opening the lid.<br/>

#### `0x1f801803` (read, banks 0 and 2): `HINTMSK`
#### `0x1f801802` (write, bank 1): `HINTMSK`
```
  0-2 ENINT    Enable IRQ on respective INTSTS bits
  3   ENBFEMPT Enable IRQ on BFEMPT
  4   ENBFWRDY Enable IRQ on BFWRDY
  5-7 -        Reserved (should be 0 when written, always 1 when read)
```
The CD-ROM drive fires an interrupt whenever (HINTMSK & HINTSTS) is non-zero.
This register is typically set to 1Fh, which allows any of the flags to trigger
an IRQ. BFEMPT and BFWRDY belong to the sound map function (CPU-uploaded
XA-ADPCM), so they don't occur in normal use. Setting HCHPCTL.SMEN is enough to
raise BFWRDY, even when nothing is played.<br/>

#### `0x1f801803` (write, bank 1): `HCLRCTL`
```
  0-2 CLRINT     Acknowledge HC05 interrupt "flags" (0=no change, 1=clear)
  3   CLRBFEMPT  Acknowledge BFEMPT                 (0=no change, 1=clear)
  4   CLRBFWRDY  Acknowledge BFWRDY                 (0=no change, 1=clear)
  5   SMADPCLR   Clear sound map XA-ADPCM buffer    (0=no change, 1=clear/stop playback)
  6   CLRPRM     Clear parameter FIFO               (0=no change, 1=clear)
  7   CHPRST     Reset decoder chip                 (0=no change, 1=reset)
```
Setting bits 0-4 resets the corresponding flags in HINTSTS. Normally one should
write 07h to reset the HC05 interrupt flags, or 1Fh to acknowledge all IRQs.
Acknowledging individual HC05 flags is possible but completely useless. For
example, writing 01h changes the acknowledge cause (3) to the complete cause (2).
After acknowledge, the result FIFO is drained. If there is a pending command,
that command then gets sent to the controller.<br/>
Do not write HCLRCTL twice in a row: the second write can be lost. This was seen with
40h (CLRPRM) right after 1Fh, on SCPH-1000, SCPH-5501 and SCPH-7001. Set all the bits
in one write, for example 5Fh to acknowledge all IRQs and clear the parameter
FIFO.<br/>
Setting CHPRST results in a complete reset of the decoder. It also restarts the
HC05 firmware: the decoder reports the reset to the HC05 (HCRISD bit), which then
stops the spindle motor and continues as after power-up. Unlike the Reset command
(1Ch), this sends no acknowledge (taken from the firmware, vC0 to vC3, not
tested). It is unclear if the CD-ROM DSP is reset, too. The decoder has an
"external reset" pin which is pulled low when setting CHPRST.<br/>

#### Caution - Unstable IRQ Flag polling
IRQ flag changes aren't synced with the MIPS CPU clock. If more than one bit
gets set while the CPU is reading, the CPU occasionally sees only one of the
newly set bits:<br/>
```
  0 ----------> 3   ;99.9%  normal case acknowledge causes
  0 ----------> 5   ;99.9%  normal case error causes
  0 ---> 1 ---> 3   ;<0.1%  glitch: occurs about once per several thousand acknowledge causes
  0 ---> 4 ---> 5   ;0.1%   glitch: occurs about once per one to several thousand error causes
```
As a workaround, do something like:<br/>
```
 @@polling_lop:
  irq_flags = [1F801803h] AND 07h       ;<-- 1st read (may be still unstable)
  if irq_flags = 00h then goto @@polling_lop
  irq_flags = [1F801803h] AND 07h       ;<-- 2nd read (should be stable now)
  handle irq_flags and acknowledge them
```
The problem applies only when manually polling the IRQ flags. An actual IRQ
handler is triggered when the flags get nonzero, and the flags have stabilized
by the time the handler reads them. There is one exception: a combination of
cause 10h (BFWRDY) followed by cause 3 (INT3, acknowledge) can also have unstable
LSBs within the IRQ handler.<br/>
The problem occurs only on older consoles (like LATE-PU-8), not on newer
consoles (like PSone).<br/>

#### `0x1f801802` (write, bank 2): `ATV0` (L->L volume)
#### `0x1f801803` (write, bank 2): `ATV1` (L->R volume)
#### `0x1f801801` (write, bank 3): `ATV2` (R->R volume)
#### `0x1f801802` (write, bank 3): `ATV3` (R->L volume)
Allows to configure the CD for mono/stereo output. For example, the values
"80h,0,80h,0" produce normal stereo volume, and "40h,40h,40h,40h" produce mono
output of equivalent volume.<br/>
For bigger values, the hardware has incomplete saturation support. Up to double
volume it works. For example, overflows that occur on "FFh,0,FFh,0" or
"80h,80h,80h,80h" are clipped to min/max levels. Above double volume, for example
mono with quad-volume "FFh,FFh,FFh,FFh", it does not work properly. The sum is cut
to 17bit before it is saturated, so loud samples wrap around to the opposite sign
(tested with XA-ADPCM and CD-DA).<br/>

```
  0-7  Volume Level (00h..FFh) (00h=Off, FFh=Max/Double, 80h=Default/Normal)
```
After changing these registers, the CHNGATV flag in ADPCTL must be set.<br/>
Spyro the Dragon sets volume using these registers depending on whether mono or
stereo sound is selected in the options menu. The stereo setting sets ATV0, ATV2
to 7Fh and ATV1, ATV3 to 00h. The mono setting sets every register to 3Fh. 
Resident Evil 2 uses these ports to produce fade-in/fade-out effects. For that
purpose, it should be much easier to use Port 1F801DB0h.<br/>

#### `0x1f801803` (write, bank 3): `ADPCTL`
```
  0    ADPMUTE Mute XA-ADPCM           (1=mute)
  1-4  -       Reserved                (should be 0)
  5    CHNGATV Apply ATV0-ATV3 changes (0=no change, 1=apply)
  6-7  -       Reserved                (should be 0)
```

#### `0x1f801801` (write, bank 1): `WRDATA`
```
  0-7  Data
```
Used to upload sectors to the decoder for sound map XA-ADPCM playback.<br/>
This register seems to be restricted to 8bit bus. It is unknown if/how the PSX
DMA controller can write to it, as DMA might support only 16bit data for
CDROM.<br/>

#### `0x1f801801` (write, bank 2): `CI`
```
  0    S/M      Channel count   (0=mono, 1=stereo)
  1    -        Reserved        (should be 0)
  2    FS       Sample rate     (0=37800Hz, 1=18900Hz)
  3    -        Reserved        (should be 0)
  4    BITLNGTH Bits per sample (0=4bit, 1=8bit)
  5    -        Reserved        (should be 0)
  6    EMPHASIS Emphasis filter (0=off, 1=on)
  7    -        Reserved        (should be 0)
```
Used to configure the decoder for sound map XA-ADPCM playback (does not affect
playback of XA-ADPCM sectors from the disc). Uses the same format as the
"codinginfo" field in XA sector headers.<br/>

#### BUSYSTS flag
Indicates whether a new command can be sent:<br/>
```
  0=Ready to send a new command
  1=Command written, not yet taken and acknowledged by the HC05
```
The decoder sets this bit when COMMAND is written. Only the HC05 clears it,
just before it posts the acknowledge or error cause (earlier for Init).<br/>
Trying to send a new command in the Busy-phase causes malfunction. The older
command gets lost if the HC05 has not read it yet, because the command register
holds only one byte. The newer command executes, returns its results and
triggers an interrupt. If the HC05
is already executing the older command, then the newer one gets lost: the HC05
clears BUSYSTS and its own command flag only at the end of the older command,
and that removes the newer command as well. In both cases there is only one
acknowledge for the two commands (measured with Nop and Getparam on SCPH-1000 to
SCPH-9002). Reportedly the controller hangs afterwards, but that did not happen in
these tests. So
always wait at least until BUSYSTS goes off before sending a command.<br/>
When BUSYSTS goes off, a new command may be sent immediately, even if the
response from the previous command wasn't received yet. The exception is
[Init](#init-command-0ah-acknowledgestat-completestat), which clears BUSYSTS too
early. However, the behavior when doing this is unpredictable:<br/>

- The new command may stay in the Busy-phase until the IRQ from the previous
  command is acknowledged. The actual transmission of the new command starts at
  that point.
- The new command may take precedence over the execution of the previous one. This
  seems to be related to the specific combination of commands sent.

To avoid both cases, wait for the interrupt status bits in HINTSTS to be 0 before
sending a new command.<br/>

```
Pause -> Wait for acknowledge IRQ -> clear IRQ (write 0x1f to HCLRCTL) -> SetMode/Pause/Stop/SetMode/SeekL/...
ReadN/ReadS -> Wait for acknowledge IRQ -> clear IRQ (write 0x1f to HCLRCTL) -> SetMode/SetLoc/...
```
The sequences above do not drop any of the two commands. They execute
sequentially. However, the second response of Pause is dropped if the next command
is sent before it.<br/>
<br/>

```
Stop -> Wait for acknowledge IRQ -> clear IRQ (write 0x1f to HCLRCTL) -> SetMode/Pause/...
```
The sequence above drops the second response of Stop(), and then executes the
next command.<br/>




#### Misc
Performing a 32-bit read from 1F801800h will return the HSTS register's value
repeated four times, as the "auto increment" flag in the BIU configuration
register for the CD-ROM (at 1F801018h) is disabled by default. Enabling it will
restore the correct behavior but will also break CD-ROM DMA reads, which rely on
the bus interface splitting each 32-bit word transfer into four sequential byte
reads from RDDATA. With auto increment on (bit 13), a 32-bit read from 1F801800h
returns HSTS, RESULT, RDDATA and HINTMSK or HINTSTS (depending on the bank), and takes
one byte out of the result FIFO.<br/>
For 16-bit and 32-bit writes, see
[Partial-Word Writes to MMIO](../system/partialwordwrites.md#sbus-behavior).<br/>

#### To init the CD
```
  -Flush all IRQs
  -HCHPCTL=0
  -Com_Delay=4901 (=1325h) (Port 1F801020h) (means 16bit or 32bit write?)
     (the write seems to be 32bit, clearing the upper16bit of the register)
  -Send two Nop commands
  -Send Command 0Ah (Init)
  -Demute
```

#### Seek-Busy Phase
Warning: most or all of the info in the quote below appears to be incorrect, or
else the quote is too confusing to be understood correctly. Reportedly:<br/>
"You should not send some commands while the CD is seeking (ie. Nop returns
with bit6 set). Thing is that stat only gets updated after a new command. I
haven't tested this for other command, but for the play command (03h) you can
just keep repeating the \[which?\] command and checking stat returned by that,
for bit6 to go low (and bit7 to go high in this case). If you don't and try to
do a getloc \[GetlocP and/or GetlocL?\] directly after the play command reports
it's done \[what done? meaning sending start-to-play was "done"? or meaning play
reached end-of-disc?\], the CD will stop. (I guess the CD can't get it's current
location while it's seeking, so the logic stops the seek to get an exact fix,
but never restarts..)"<br/>

#### Sound Map Flowchart
Sound Map mode allows to output XA-ADPCM from Main RAM (rather than from
CDROM).<br/>
```
  SPU: Init Master Volume Left/Right (Port 1F801D80h/1F801D82h)
  SPU: Init CD Audio Volume Left/Right (Port 1F801DB0h/1F801DB2h)
  SPU: Enable CD Audio (Port 1F801DAAh.Bit0=1)
  CDROM/CMD: send Stop command (probably better to avoid conflicts)
  CDROM/CMD: send Demute command (if muted) (but works only if disc inserted)
  CDROM/HOST: init CI register with XA-ADPCM coding info
  CDROM/HOST: enable ADPCM (ADPMUTE=0)  ;probably needed?
  ... set dummy addr/len with DISHXFRC=1 ?  <-- NOT required !
  for each block:
    set HCHPCTL=60h (SMEN and BFWR, both required)
    transfer 900h bytes (same format as ADPCM sectors) (WRDATA)
    wait for BFWRDY, then acknowledge it
  Note: Before sending a byte, one should wait for DRQSTS
  Note: ADPCM output doesn't start until the last (900h'th) byte is transferred
```
HCHPCTL must be written again before every block. If it is written only once,
the first block plays and the decoder then reports BFEMPT. DRQSTS stays set for
exactly 900h bytes per block. With SMEN alone, BFWRDY is set by the HCHPCTL
write but DRQSTS never is. With BFWR alone, the bytes go to the sector buffer,
which accepts 1000h of them, and nothing is played. Writing E0h instead of 60h
behaves the same.<br/>

The firmware version alone does not decide whether sound map produces output:
two SCPH-5501 units with the same firmware (97-01-10) give opposite results.
The cause is unknown.<br/>
```
  Console     Firmware   Sound map output
  SCPH-1000   95-05-16   yes
  SCPH-1001   95-07-24   silent (handshake completes, no audio)
  SCPH-5501   97-01-10   yes on one unit, silent on another
  SCPH-7001   97-08-14   yes
  SCPH-9002   99-02-01   yes
```
Sound Map mode may be very useful for testing XA-ADPCM directly from within an
exe file, without needing a cdrom with ADPCM sectors. Sound Map supports both
4bit and 8bit compression, while the SPU supports only 4bit.<br/>
Caution: If ADPCM wasn't playing and one sends one 900h-byte block, the block is
stored in one of three 900h-byte slots in SRAM. When the ADPCM output starts, the
hardware plays one of the three slots more or less randomly. That is not
necessarily the slot that was updated most recently.<br/>



##   CDROM Controller Command Summary
#### Command Summary
| Opcode      | Command      | Parameters        | Acknowledge response                                    | Completion response                           | Notes                                            |
| ----------: | :----------- | :---------------- | :------------------------------------------------------ | :-------------------------------------------- | :----------------------------------------------- |
|      `0x00` | _Unused_     |                   | error: `0x11`, `0x40`                                    |                                               |                                                  |
|      `0x01` | `Nop`        |                   | acknowledge: status                                            |                                               |                                                  |
|      `0x02` | `Setloc`     | min, sec, frame   | acknowledge: status                                            |                                               |                                                  |
|      `0x03` | `Play`       | track (optional)  | acknowledge: status                                            |                                               |                                                  |
|      `0x04` | `Forward`    |                   | acknowledge: status                                            |                                               | Error if disc is spun down                       |
|      `0x05` | `Backward`   |                   | acknowledge: status                                            |                                               | Error if disc is spun down                       |
|      `0x06` | `ReadN`      |                   | acknowledge: status                                            |                                               |                                                  |
|      `0x07` | `MotorOn`    |                   | acknowledge: status                                            | complete: status                                  |                                                  |
|      `0x08` | `Stop`       |                   | acknowledge: status                                            | complete: status                                  |                                                  |
|      `0x09` | `Pause`      |                   | acknowledge: status                                            | complete: status                                  |                                                  |
|      `0x0a` | `Init`       |                   | acknowledge: status (late)                                     | complete: status                                  |                                                  |
|      `0x0b` | `Mute`       |                   | acknowledge: status                                            |                                               |                                                  |
|      `0x0c` | `Demute`     |                   | acknowledge: status                                            |                                               |                                                  |
|      `0x0d` | `Setfilter`  | file, channel     | acknowledge: status                                            |                                               |                                                  |
|      `0x0e` | `Setmode`    | mode              | acknowledge: status                                            |                                               |                                                  |
|      `0x0f` | `Getparam`   |                   | acknowledge: status, mode, `0x00`, file, channel               |                                               |                                                  |
|      `0x10` | `GetlocL`    |                   | acknowledge: min, sec, frame, mode, file, channel, sm, ci      |                                               | Error if disc is spun down                       |
|      `0x11` | `GetlocP`    |                   | acknowledge: track, index, rmin, rsec, rframe, min, sec, frame |                                               | Error if disc is spun down                       |
|      `0x12` | `Setsession` | session           | acknowledge: status                                            | complete: status                                  |                                                  |
|      `0x13` | `GetTN`      |                   | acknowledge: status, first, last                               |                                               |                                                  |
|      `0x14` | `GetTD`      | track             | acknowledge: status, min, sec                                  |                                               |                                                  |
|      `0x15` | `SeekL`      |                   | acknowledge: status                                            | complete: status                                  |                                                  |
|      `0x16` | `SeekP`      |                   | acknowledge: status                                            | complete: status                                  |                                                  |
| `0x17-0x18` | _Unused_     |                   | error: `0x11`, `0x40`                                    |                                               |                                                  |
|      `0x19` | `Test` \*    | sub, ...          | acknowledge: ...                                               |                                               |                                                  |
|      `0x1a` | `GetID` \*   |                   | acknowledge: status                                            | complete/error: status, flag, type, atip, `"SCEx"` |                                                  |
|      `0x1b` | `ReadS`      |                   | acknowledge: status                                            |                                               |                                                  |
|      `0x1c` | `Reset`      |                   | acknowledge: status                                            |                                               | Reboots HC05, requires delay after sending       |
|      `0x1d` | `GetQ` \*    | adr, point        | acknowledge: status                                            | complete: subq\[10\], peakl                       | Version `0xc1`+, error if disc is spun down      |
|      `0x1e` | `ReadTOC` \* |                   | acknowledge: status (late)                                     | complete: status                                  | Version `0xc1`+                                  |
|      `0x1f` | `VideoCD` \* | sub, ...          | acknowledge: status, ...                                       |                                               | SCPH-5903 only                                   |
| `0x20-0x4f` | _Unused_     |                   | error: `0x11`, `0x40`                                    |                                               |                                                  |
|      `0x50` | `Unlock0` \* |                   | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x51` | `Unlock1` \* | `"Licensed by"`   | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x52` | `Unlock2` \* | `"Sony"`          | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x53` | `Unlock3` \* | `"Computer"`      | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x54` | `Unlock4` \* | `"Entertainment"` | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x55` | `Unlock5` \* | `"<region>"`      | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x56` | `Unlock6` \* |                   | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
|      `0x57` | `Lock` \*    |                   | error: `0x11`, `0x40` (even when successful)             |                                               | Version `0xc1`+, does nothing on Japanese models |
| `0x58-0x5f` | _Unused_     |                   |                                                         |                                               | Crashes the HC05 (error `0x40` on version `0xc0` and Japanese models) |
| `0x60-0xff` | _Unused_     |                   | error: `0x11`, `0x40`                                    |                                               |                                                  |

The following commands generate additional responses while reading:

| Opcode | Command    | Data responses                                                       |
| -----: | :--------- | :------------------------------------------------------------------- |
| `0x03` | `Play`     | data ready: status, track, index, (r)min, (r)sec, (r)frame, peakl, peakh   |
| `0x04` | `Forward`  | data ready: status, track, index, (r)min, (r)sec, (r)frame, peakl, peakh   |
| `0x05` | `Backward` | data ready: status, track, index, (r)min, (r)sec, (r)frame, peakl, peakh   |
| `0x06` | `ReadN`    | data ready: status (sector data must be read separately via RDDATA or DMA) |
| `0x1b` | `ReadS`    | data ready: status (sector data must be read separately via RDDATA or DMA) |

\* denotes commands that are not officially documented.

#### sub\_function numbers (for command 19h)
Test commands are invoked with command number 19h, followed by a sub\_function
number as first parameter byte. The Kernel seems to be using only sub\_function
20h (to detect the CDROM Controller version).<br/>
```
  sub  params  response           ;Effect
  00h      -   acknowledge(stat)         ;Force motor on, clockwise, even if door open
  01h      -   acknowledge(stat) ;CX(E6) ;Force motor on, anti-clockwise, super-fast
  02h      -   acknowledge(stat) ;CX(EE) ;Force motor on, anti-clockwise, super-fast
  03h      -   acknowledge(stat)         ;Force motor off (ignored during spin-up)
  04h      -   acknowledge(stat)         ;Start SCEx reading and reset counters
  05h      -   acknowledge(total,success);Stop SCEx reading and get counters
  06h *    n   acknowledge(old)  ;\early ;Adjust balance in RAM, send CX(30+n XOR 7)
  07h *    n   acknowledge(old)  ; PSX   ;Adjust gain in RAM, send CX(38+n XOR 7)
  08h *    n   acknowledge(old)  ;/only  ;Adjust balance in RAM only
  06h..0Fh -   error(11h,10h)      ;N/A (11h,20h when NONZERO number of params)
  10h      -   acknowledge(stat) ;CX(..) ;Force motor on, anti-clockwise, super-fast (?)
  11h      -   acknowledge(stat) ;CX(03) ;Move Lens Up (leave parking position)
  12h      -   acknowledge(stat) ;CX(02) ;Move Lens Down (enter parking position)
  13h      -   acknowledge(stat) ;CX(28) ;Move Lens Outwards
  14h      -   acknowledge(stat) ;CX(2C) ;Move Lens Inwards
  15h      -   acknowledge(stat) ;CX(22) ;If motor on: Move outwards,inwards,motor off
  16h      -   acknowledge(stat) ;CX(23) ;Sled motor on, inwards
  17h      -   acknowledge(stat) ;CX(E8) ;Force motor on, clockwise, super-fast
  18h      -   acknowledge(stat) ;CX(EA) ;Force motor on, anti-clockwise, super-fast
  19h      -   acknowledge(stat) ;CX(25) ;Tracking and sled servo on
  1Ah      -   acknowledge(stat) ;CX(21) ;Sled servo on, tracking off
  1Bh..1Fh -   error(11h,10h)      ;N/A (11h,20h when NONZERO number of params)
  20h      -   acknowledge(yy,mm,dd,ver) ;Get cdrom BIOS date/version (yy,mm,dd,ver)
  21h      -   acknowledge(n)            ;Get Drive Switches (bit0=POS0, bit1=DOOR)
  22h ***  -   acknowledge("for ...")    ;Get Region ID String
  23h ***  -   acknowledge("CXD...")     ;Get Chip ID String for Servo Amplifier
  24h ***  -   acknowledge("CXD...")     ;Get Chip ID String for Signal Processor
  25h ***  -   acknowledge("CXD...")     ;Get Chip ID String for Decoder/FIFO
  26h..2Fh -   error(11h,10h)      ;N/A (11h,20h when NONZERO number of params)
  30h *    i,x,y     acknowledge(stat)       ;Prototype/Debug stuff   ;\supported on
  31h *    x,y       acknowledge(stat)       ;Prototype/Debug stuff   ; early PSX only
  4xh *    i         acknowledge(x,y)        ;Prototype/Debug stuff   ;/
  30h..4Fh ..        error(11h,10h)    ;N/A always 11h,10h (regardless of params)
  50h      a[,b[,c]] acknowledge(stat)       ;Servo/Signal send CX(a:b:c)
  51h **   39h,xx    acknowledge(stat,hi,lo) ;Servo/Signal send CX(39xx) with response
  51h..5Fh -         error(11h,10h)    ;N/A
  60h      lo,hi     acknowledge(databyte)   ;HC05 SUB-CPU read RAM and I/O ports
  61h..70h -         error(11h,10h)    ;N/A
  71h ***  adr       acknowledge(databyte)   ;Decoder Read one register
  72h ***  adr,dat   acknowledge(stat)       ;Decoder Write one register
  73h ***  adr,len   acknowledge(databytes..);Decoder Read multiple registers, bugged
  74h ***  adr,len,..acknowledge(stat)       ;Decoder Write multiple registers, bugged
  75h ***  -         acknowledge(lo,hi,lo,hi);Decoder Get Host Xfer Info Remain/Addr
  76h ***  a,b,c,d   acknowledge(stat)       ;Decoder Prepare Transfer to/from SRAM
  77h..FFh -         error(11h,10h)    ;N/A
  80h..8Fh a,b       ?                ;seem to do something on PS2
```
\* sub\_functions 06h..08h, 30h..31h, and 4xh are supported only in vC0 and vC1.<br/>
\*\* sub\_function 51h is supported only in BIOS version vC2 and up.<br/>
The Video CD console (SCPH-5903) reports vC2, but behaves like vC1 here: it has
the \* functions, and does not have 51h (taken from the firmware, not tested).<br/>
\*\*\* sub\_functions 22h..25h, 71h..76h supported only in BIOS version vC1 and up.<br/>

#### Unsupported GetQ,VCD,SecretUnlock (command 1Dh,1Fh,5xh)
An error cause will be returned if the command is unsupported. The Parameters are
not removed from the FIFO in that case, so they are accidentally passed to the
next command. To avoid that, clear the parameter FIFO by setting CLRPRM in
HCLRCTL after receiving the error cause.<br/>



##   CDROM - Control Commands
#### Sync - Command 00h --\> error(stat+1,40h)
Reportedly "command does not succeed until all other commands complete. This
can be used for synchronization - hence the name."<br/>
In practice it returns error code 40h (Invalid Command) instead. No firmware
version from vC0 to vC3 implements this command.<br/>

#### Setfilter - Command 0Dh,file,channel --\> acknowledge(stat)
Automatic ADPCM (CD-ROM XA) filter ignores sectors except those which have the
same channel and file numbers in their subheader. This is the mechanism used to
select which of multiple songs in a single .XA file to play.<br/>
Setfilter does not affect actual reading (sector reads still occur for all
sectors).<br/>
More precisely, the filter only applies to real-time ADPCM sectors (Real-Time
bit set in the subheader submode). All other sectors (Form 1 and Form 2 data,
and audio sectors without the Real-Time bit) are delivered to the host whatever
their file and channel numbers, with the filter (Setmode bit 3) on or off.
Real-time ADPCM sectors themselves are never delivered to the host while
Setmode bit 3 or bit 6 is set, whether their file and channel match or not.<br/>

#### Setmode - Command 0Eh,mode --\> acknowledge(stat)
```
  7   Speed       (0=Normal speed, 1=Double speed)
  6   XA-ADPCM    (0=Off, 1=Send XA-ADPCM sectors to SPU Audio Input)
  5   Sector Size (0=800h=DataOnly, 1=924h=WholeSectorExceptSyncBytes)
  4   Form2 Size  (0=Use Bit5, 1=918h=Form2 data without subheader) ;see below
  3   XA-Filter   (0=Off, 1=Process only XA-ADPCM sectors that match Setfilter)
  2   Report      (0=Off, 1=Enable Report-Interrupts for Audio Play)
  1   AutoPause   (0=Off, 1=Auto Pause upon End of Track) ;for Audio Play
  0   CDDA        (0=Off, 1=Allow to Read CD-DA Sectors; ignore missing EDC)
```
Bit4 selects a sector size of 2328 bytes (918h), starting after the subheader. It
works only for Form 2 sectors on Mode 2 discs, and it overrides Bit5 (measured on
SCPH-9002, with Form 1 and Form 2 sectors of a Mode 2 disc).<br/>
For all other sectors, the firmware does not set up the transfer address and
length, but it still sends data ready. The host then gets the buffer area that was
set up last. So Bit4 has these effects on normal data sectors (measured on
SCPH-9002):<br/>

- The sector size in Bit5 is ignored. The size is that of the last sector that was
  set up (800h, 924h or 918h). After Init, other sizes were seen, too.
- The exact Setloc position seems to be ignored. The returned sector was one from 4
  sectors before to 5 sectors after it. The same sector is returned again and again,
  until the drive overwrites that part of the buffer.
- The data ready cause returns status.Bit3=set (IdError).

With Bit0 set, ReadN, ReadS and SeekL find their target in audio tracks through
Subchannel Q. ReadN and ReadS then play the audio, with stat.Bit5 (Read) set. No
data ready is sent for audio sectors, not even with Bit0 set (measured on
SCPH-9002). With Bit0 cleared, these commands fail in audio tracks, see
SeekL.<br/>

#### Init - Command 0Ah --\> acknowledge(stat) --\> complete(stat)
Multiple effects at once. Sets mode=20h, activates drive motor, Standby, aborts
all commands.<br/>
If an Init command is already in progress (its second response is still pending),
a new Init command is acknowledged as well (measured on SCPH-5501, SCPH-7001 and
SCPH-9002). There is only one second response for both, and the spin-up does not
start again (measured on SCPH-9002).<br/>
Caution: Init clears BUSYSTS some time before it sends its acknowledge: about 0.6 ms
on SCPH-1000, 1.3 ms on SCPH-5501, and 2 ms on SCPH-9002 with the motor stopped. A
command that is written in that time gets lost, although BUSYSTS says that the
controller is ready. So after Init, always wait for the acknowledge (measured on
SCPH-1000 to SCPH-9002).<br/>

#### Reset - Command 1Ch,(...) --\> acknowledge(stat) --\> Delay(1/8 seconds)
```
  Caution: Not supported on DTL-H2000 (v01)
```
Resets the drive controller. The firmware continues as after power-up and clears
its whole RAM. Opening and closing the drive door does less: it keeps, for
example, the Setmode, Mute and unlock states (taken from the firmware, vC0 to
vC3, not tested).<br/>
The command executes no matter if/how many parameters are used
(tested with 0..7 params). The acknowledge cause indicates that the command was
started, but no interrupt indicates when the command is finished. Software must
therefore wait 1/8 seconds (or 400000h clock cycles) before sending any further
commands.<br/>
Note: Executing the command produces a click sound in the drive mechanics. The
cause is uncertain. It may be just a rapid motor on/off, but it might be
something more serious, like ignoring the /POS0 signal.<br/>

#### MotorOn - Command 07h --\> acknowledge(stat) --\> complete(stat)
Activates the drive motor. This works only if the motor was off, otherwise the
command fails with error(stat,20h). That error code normally indicates "wrong
number of parameters", but means "motor already on" in this case.<br/>
If no disc is present or the lid is open, the command fails with
error(stat,80h).<br/>
Commands like Read, Seek, and Play automatically start the Motor when needed.
This makes the MotorOn command rather useless, and it's rarely used by any
games.<br/>
Sony's libcd calls this command CdlStandby.<br/>
Myth: Older homebrew docs claim that it works similarly to "Pause". That is
wrong, the command does not pause anything. If the motor is on, it simply
triggers the error cause, without pausing reading or playing.<br/>
Note: The game "Nightmare Creatures 2" actually attempts to use MotorOn to
"pause" after reading files, but the hardware simply ignores that attempt, aside
from triggering the error cause.<br/>

#### Stop - Command 08h --\> acknowledge(stat) --\> complete(stat)
Stops the motor with magnetic brakes, and moves the drive head to the beginning
of the first track. The motor stops within a second or so, unlike power-off where
it would keep spinning for about 10 seconds. The official way to restart is
command 0Ah, but almost any command will restart it.<br/>
The first response returns the current status, already with bit5 cleared. The
second response returns the new status, with bit1 cleared.<br/>

#### Pause - Command 09h --\> acknowledge(stat) --\> complete(stat)
Aborts Reading and Playing, the motor is kept spinning, and the drive head
maintains the current location within reasonable error.<br/>
The first response returns the current status (still with bit5 set if a Read
command was active), the second response returns the new status (with bit5
cleared).<br/>
During a seek operation, Pause will fail with
error(stat,80h). This applies to explicit SeekL/SeekP seeks, and also to the
implicit seek at the beginning of ReadN/ReadS/Play. It also applies while ReadN
is trying to read a bad sector again. The error stops when the drive has
found the target position (measured on SCPH-9002, except for ReadS).<br/>
After a Read, the second response comes about 8 sector periods after the most
recent sector (107 to 111 ms at normal speed, 54 to 60 ms at double speed), or
after 70 to 81 ms and 35 to 42 ms if only one sector was received since the Read
began. What counts as the most recent sector is described in Setloc, Read, Pause
below (both measured on SCPH-7001 and SCPH-9002).<br/>

#### Data/ADPCM Sector Filtering/Delivery
The PSX CDROM BIOS first tries to send sectors to the ADPCM decoder. If that
doesn't work out, it tries to send them to the main CPU. If that doesn't work out
either, it silently ignores the sector.<br/>
```
 try_deliver_as_adpcm_sector:
  reject if CD-DA AUDIO format
  reject if sector isn't MODE2 format
  reject if adpcm_disabled(setmode.6)
  reject if filter_enabled(setmode.3) AND selected file/channel doesn't match
  reject if submode isn't audio+realtime (bit2 and bit6 must be both set)
  deliver: send sector to xa-adpcm decoder when passing above cases
 try_deliver_as_data_sector:
  reject data-delivery if "try_deliver_as_adpcm_sector" did do adpcm-delivery
  reject if filter_enabled(setmode.3) AND submode is audio+realtime (bit2+bit6)
  send data ready+data, unless there's another INT pending
  if an INT is pending: try again in each mainloop pass, with the same checks,
   until the sector is delivered or a newer sector replaces it
```
The firmware also tries to deliver a waiting sector when the decoder reports the
end of a host transfer. That attempt does check file/channel (if filtering is
enabled). A sector that fails this check is not lost, because the normal attempt
follows in the same mainloop pass (taken from the firmware, vC0 to vC3, not
tested).<br/>



##   CDROM - Seek Commands
#### Setloc - Command 02h,amm,ass,asect --\> acknowledge(stat)
Sets the seek target, but does not start the seek operation yet. The actual seek
is invoked by certain commands:<br/>

- SeekL (Data) and SeekP (Audio) do plain seeks, and Pause after completion.
- ReadN/ReadS are similar to SeekL, and start reading data after the seek
  operation.
- Play is similar to SeekP, and starts playing audio after the seek operation.

The amm,ass,asect parameters refer to the entire disk, not to the current track.
Each of these parameters is encoded as BCD values, not binary. To seek to a
specific location within a specific track, use GetTD to get the start address of
the track, and add the desired time offset to it.<br/>
All three parameters must be valid packed BCD, with ass &lt; 60h and asect &lt; 75h;
invalid or out-of-range values return error(stat,10h).<br/>

#### SeekL - Command 15h --\> acknowledge(stat) --\> complete(stat)
Seek to Setloc's location in data mode. This uses the position data in the data
sector headers, which exists only on Data tracks, not on CD-DA Audio tracks (see below for
these).<br/>
After the seek, the disk stays on the seeked location forever. When seeking
sector N, it stays at around N-8..N-0 in single speed mode, or at around N-5..N+2
in double speed mode. This command will stop any current or pending ReadN or
ReadS: no data ready comes after the first response (SeekP does the same, both
measured on SCPH-7001 and SCPH-9002).<br/>
In audio tracks, the result depends on Setmode Bit0 (CDDA). When it is set, SeekL
finds its target through Subchannel Q, and sends the normal second response. When
it is cleared, SeekL waits for a data sector header. The first response is okay,
but the second response is error(06h,04h), and the drive motor stops. On a
SCPH-9002, that error came 3.7 to 8.5 seconds after the command (reportedly after
two seconds or so, and not always). ReadN and ReadS fail in the same way, after 4 to
8.5 seconds.<br/>

#### SeekP - Command 16h --\> acknowledge(stat) --\> complete(stat)
Seek to Setloc's location in audio mode. This uses the Subchannel Q position
data, which works on both Audio and Data disks.<br/>
After the seek, the disk stays on the seeked location forever. When seeking
sector N, it stays at around N-9..N-1 in single speed mode, or at around N-2..N
in double speed mode. This command will stop any current or pending ReadN or
ReadS.<br/>
Note: Some older docs claim that SeekP uses only "MM:SS" of the "MM:SS:FF"
position from Setloc. That is wrong, it does seek to MM:SS:FF (verified on a
PSone).<br/>
After the seek, status is stat.bit7=0 (ie. audio playback off), until sending a
new Play command (without parameters) to start playback at the seeked location.<br/>

#### SetSession - Command 12h,session --\> acknowledge(stat) --\> complete(stat)
Seeks to session (ie. moves the drive head to the session, with stat bit6 set
during the seek phase).<br/>
When issued during active-read or active-play, the command returns error code 80h.<br/>
When issued during play-spin-up, play is aborted.<br/>
```
  ___Errors___
  session = 00h causes error code 10h.     ;error(03h,10h), no 2nd/3rd response
  ___On a non-multisession-disk___
  session = 01h passes okay.               ;acknowledge(stat), and once complete(stat)
  session = 02h or up causes seek error    ;acknowledge(stat), and twice error(06h,40h)
  ___On a multisession-disk with N sessions___
  session = 01h..N+1 passes okay   ;where N+1 moves to the END of LAST session
  session = N+2 or higher causes seek error  ;2nd response = error(06h,20h)
```
After a seek error, the disk stops spinning at the 2nd response, restarts
spinning for 1 second or so, and then stops spinning forever. The following
gettn/gettd/getid/getlocl/getlocp commands fail with error 80h.<br/>
On a SCPH-9002 with a two-session CD-R (session 2 holding a single Mode 2 track),
the outcomes are less tidy than the table above:
```
  session = 01h  acknowledge, complete after about 1.9 seconds
  session = 02h  acknowledge, then one of (14 attempts on the same disc):
                   complete after 3.7..6.7 s, TOC switched to session 2   (5x)
                   complete after 2.4 s, TOC still the session 1 one      (1x)
                   error(06h,20h) after 3.6..5.4 s                        (8x)
  session = 03h  acknowledge, then error(06h,20h) after 6.8..7.7 s (every attempt while spinning)
  session = 09h  acknowledge, then error(06h,40h) after ~9.9 s, or (06h,20h) after ~4 s
```
So on this drive N+1 did not pass, and the error code for a session past the last
one varies between 20h and 40h. Only "acknowledge(stat), then an error with stat
06h" was consistent.<br/>
The firmware sends 20h when it reaches a lead-out while searching for the
session, and 40h when it finds no lead-in within about 10 seconds (taken from
the firmware, vC1 to vC3).<br/>
After a switch to session 2, GetTN returns 02h,02h, GetTD(0) returns the lead-out
of session 2, GetTD(1) fails with error 10h, and GetTD(2) returns the start of
the session 2 track.<br/>
After a seek error, the drive did not always stop. GetTN/GetTD kept failing with
error 80h, but a Setloc/ReadN into session 2 still returned the correct sectors
in 5 of 7 cases. In the other 2 the motor was off (stat 01h) and every later
command failed with error 80h.<br/>
The command automatically reads the TOC of the new session. BUG: Older CD
Firmwares (16 May 1995 and older) don't clear the old TOC when loading Session 1.
In that case SetSession(1) may update some (not all) TOC entries, ending up with
a mixup of old and new TOC entries.<br/>
There seems to be no way to determine the current session's number (via Getparam
or so). More important, there seems to be no way to determine if the disk is a
multi-session disk or not, except by trial. On single-session disks, such a trial
causes a seek error, which would probably stop the drive motor.<br/>
For setloc, one must probably specify minutes within the 1st track of the new
session. The 1st track of the 1st session usually/always starts at 00:02:00. For
other sessions one would probably need to use GetTD.<br/>



##   CDROM - Read Commands
#### ReadN - Command 06h --\> acknowledge(stat) --\> data ready(stat) --\> datablock
Read with retry. The command responds once with "stat,acknowledge", and then
repeatedly sends "stat,data ready --\> datablock". This continues even after a
successful read has occurred. Use the Pause command to terminate the repeated
data ready responses.<br/>
If you are reading an unlicensed disk without a modchip or first unlocking the drive, 
this command will first trigger an error cause, without triggering acknowledge or data ready.
This error cause is accompanied by the stat byte 0x3 and the following error byte 0x40,
indicating an invalid command. This can be avoided by first unlocking the drive.<br/>
When a sector can't be read without errors, ReadN sends no response for it. It
seeks back to that sector and tries again. If this does not succeed, the command
ends with error(06h,04h), and the motor stops. On a SCPH-9002, that error came 30
to 51 seconds after the ReadN command.<br/>
A sector counts as bad if the decoder reports uncorrected errors, or if its
header is damaged, doesn't follow the header of the previous sector, or is more
than one second away from the Subchannel Q position. There is one exception:
sectors that follow a Mode 2 sector with the Real-Time bit set are not retried.
They are handled as described for ReadS (taken from the firmware, vC0 to vC3, not
tested).<br/>
====<br/>
Audio CDs, and discs whose region does not match the console region, return error
code 40h, unless the drive was unlocked or a modchip is installed. It was
reported that enabling CDDA via Setmode avoids this error, too. The firmware does
not check the Setmode value here: only the disc's license check and the unlock
state count (taken from the firmware, vC0 to vC3, not tested with such a disc).
See Setmode for what CDDA mode does.<br/>
====<br/>
However, Read seems to work on unlicensed CD-R's, with these differences:<br/>

- The returned data is the whole sector or so. The 2048 data bytes are preceded
  by a 12byte header, and probably (or maybe) followed by error-correction info.
- The total received data in the Data Fifo is 4096 bytes. The last bytes are
  probably garbage.
- Error correction is not performed by hardware, so the 2048 data bytes may be
  corrupted. If the error correction info is received, then error correction
  could be performed by software.
- Setloc doesn't seem to work accurately on unlicensed CD-R's.

====<br/>
```
     ;Read returns 11h,40h or 13h,40h, too, until the disc was checked, with and
     ;without CDDA mode (up to about 7 seconds after a Reset)
```
After receiving data ready, the Kernel does,<br/>
```
  [1F801800h]=00h
  00h=[1F801800h]
  [1F801803h]=00h
  00h=[1F801803h]
  [1F801800h]=00h
  [1F801803h]=80h
```
and then,<br/>
```
  [1F801018h]=00020943h  ;cdrom_delay
  [1F801020h]=0000132Ch  ;com_delay
```
then,<br/>
```
  x=[1F8010F4h] AND 00FFFFFFh   ;result is 00840000h
  [1F8010F4h] = x OR 00880000h
  [1F8010F0h] = [1F8010F0h] OR 00008000h
  [1F8010B0h] = A0010000h ;addr
  [1F8010B4h] = 00010200h ;LSBs=num words, MSBs=ignored/bullshit
  [1F8010B4h] = 11000000h ;DMA control
```
thereafter,<br/>
```
  [1F801800h]=01h
  [1F801803h]=40h    ;reset parameter fifo
  [0]=00000000h
  [0]=00000001h
  [0]=00000002h
  [0]=00000003h
  [1F801800h]=00h
  [1F801801h]=09h    ;command9 (pause)
```

#### ReadS - Command 1Bh --\> acknowledge(stat) --\> data ready(stat) --\> datablock
Read without automatic retry. The only difference to ReadN is the handling of bad
sectors (see ReadN). ReadS doesn't read them again. It sends data ready for the
bad sector with two response bytes: stat with bit2 set, and 04h. The data of the
bad sector can be read as usual, and reading continues with the next sector
(taken from the firmware, vC0 to vC3, not tested). This is useful for streaming
video, where a retry would interrupt the stream.<br/>

#### ReadN/ReadS
Both ReadN/ReadS are reading data sequentially, starting at the sector
specified with Setloc, and then automatically reading the following sectors.<br/>

#### CDROM Incoming Data / Buffer Overrun Timings
The Read commands continuously receive 75 sectors per second (or 150 sectors at
double speed), and the software must be fast enough to process that amount of
incoming data. The drive does not queue finished sectors for the host. Only one
data ready interrupt can be pending. When it is acknowledged, the next one
delivers the newest decoded sector, skipping any sectors decoded in between.<br/>
Leaving a data ready interrupt unacknowledged for up to one sector period (1/75
second at single speed) loses nothing. Every further period skips one sector:
after k periods, the next sector delivered is the previous one plus k.<br/>
The decoded sectors themselves sit in a ring in the drive's buffer RAM, and a
pending sector is only readable until that ring comes back around to it. On
SCPH-9002 consoles the ring holds 8 sectors: the pending sector's data starts
being overwritten by the sector 8 positions later about 6 sector periods after
its data ready interrupt, the end of the sector about one period later. Other board revisions
(with a separate 32Kx8 sector SRAM) have not been measured. The firmware
versions vC0 to vC3 all set the same buffer end address (5D23h), so the ring
should have 8 sectors there, too.<br/>
The relevant steps for receiving data are:<br/>
```
  Wait for Interrupt Request (data ready)    ;indicates that data is available
  Send Data Request (BFRD=1)                 ;accept data
  Acknowledge data ready                     ;
  Copy Data to Main RAM (via I/O or DMA)     ;read data
```
The Data Request accepts the data for the currently pending interrupt. It should
usually be issued between receiving and acknowledging data ready.<br/>
It can also be issued shortly after the acknowledge. Even if a newer sector is
already waiting, the next interrupt follows the acknowledge only after a short
delay (0.4 to 1.4 ms). Data Requests during that period seem to be still treated
as belonging to the old interrupt. A Data Request issued after that next
interrupt has arrived reads the newer sector.<br/>
If a buffer overrun has occurred before issuing the Data Request, then wrong data
will be received, ie. some sectors will be skipped. The hardware doesn't seem to
support a buffer-overrun error flag, but this is not certain. See the GetlocL
description for a possible way to detect buffer-overruns.<br/>
Issuing the Data Request does not lock the sector's data in the buffer RAM. On
SCPH-9002, when the transfer is done more than about 6 sector periods after the
data ready interrupt, only the first few bytes (presumably those the Data
Request already moved into the data FIFO) belong to the requested sector; the rest comes from the
sector 8 positions later. Read the data promptly after the Data Request.<br/>

#### ReadTOC - Command 1Eh --\> acknowledge(stat) --\> complete(stat)
```
  Caution: Supported only in BIOS version vC1 and up. Not supported in vC0.
```
Reread the Table of Contents of current session without reset. The command is
rather slow, the second response appears after about a 1 second delay. The
command itself returns only status information. To get the actual TOC info, use
the GetTD and GetTN commands.<br/>
Note: The TOC contains information about the tracks on the disk. It does not
contain file names or so, that kind of information is obtained via Read commands.
The TOC is read automatically on power-up, when opening/closing the drive door,
and when changing sessions. So, normally, it isn't required to use this
command.<br/>

#### Setloc, Read, Pause
A normal CDROM access (such as reading a file) consists of three commands:<br/>
```
  Setloc, Read, Pause
```
Normally one shouldn't change the order of those commands. If one does, the
following rules apply:<br/>

- Setloc memorizes the wanted target and marks it as unprocessed. It has no other
  effect: it doesn't start reading or seeking, and doesn't interrupt or redirect
  any active reads.
- If Read is issued with an unprocessed Setloc, the drive automatically seeks the
  Setloc location and marks Setloc as processed.
- The same goes for a Read with an unprocessed Setloc while reading is in
  progress, without a Pause. No more sectors of the old read arrive after the
  acknowledge. The stat of the acknowledge still has the read bit, and the seek
  bit replaces it 1 to 9 ms later. Without a read in progress the acknowledge
  doesn't have the read bit. Sony's libds waits for the read bit before it sends
  the next command.
- If Read is issued without an unprocessed Setloc while reading is already in
  progress, it just continues reading.
- If Read is issued without an unprocessed Setloc after reading was Paused,
  reading resumes one sector before the most recently received sector. For
  example, after a Pause that follows receiving 00:02:21, the next Read returns
  00:02:20 first, then 00:02:21 again. But it never goes back before the sector
  where the previous Read began: if that one was the only sector received, the
  next Read returns it again. Rise 2 relies on this: it reads the first sector of
  a file for its header, and then the whole file without a new Setloc.
- If the Pause comes late, more than about 1/3 of a sector period after the last
  sector (4 to 5 ms at normal speed, 1.5 to 2.2 ms at double speed), then the next
  sector counts as the most recent one although it is never received. So the next
  Read starts one sector later: with the last received sector.

#### Time Until the First Sector
After a short jump, the first sector of a Read has to wait for the disc to come
round. One turn of the disc is about 9.5 sectors at the start of the disc, and 17
sectors at 35:30 (on a CD-R it was 9.8 and 17). In between, it is about
sqrt(89.5+0.00121\*n), where n is the sector number. For a Read that is sent right
after a sector was received, with a target of d sectors after that sector:<br/>

- If the target lies ahead by less than one turn, the drive just keeps reading:
  the target arrives after d sector periods. The only exception was d=1 at double
  speed. There, the two commands often take too long, and it arrives one turn
  later.
- Otherwise, let T be the time until the target passes the head for the first time,
  which is d sector periods, plus or minus as many whole turns as needed to get
  between zero and one turn. If T is at least 67 ms (at double speed: 44 ms), then
  the target arrives after T. If T is less than 30 ms (double speed: 23 ms), it
  arrives one turn later. For a T in between, it arrives two turns later.

For example, going back by one sector near the start of the disc takes 114 ms at
normal speed and 57 ms at double speed, and going back by five sectors takes 314
ms and 157 ms. All these times were within 1/20 of a sector period on an SCPH-7001
and an SCPH-9002, for jumps of up to 40 sectors in both directions. Times near one
of the limits came out either way.<br/>
Longer jumps take additional time for moving the head: mostly 0.1 to 0.4 seconds
in total for 400 sectors, and 0.4 to 0.9 seconds for 100000 sectors.<br/>




##   CDROM - Status Commands
#### Status code (stat)
The 8bit status code is returned by the Nop command and many other commands.
The meaning of the separate stat bits is:<br/>
```
  7  Play          Playing CD-DA         ;\only ONE of these bits can be set
  6  Seek          Seeking               ; at a time (ie. Read/Play won't get
  5  Read          Reading data sectors  ;/set until after Seek completion)
  4  ShellOpen     Once shell open (0=Closed, 1=Is/was Open)
  3  IdError       (0=Okay, 1=GetID denied) (also set by Setmode.Bit4=1, except on Form 2 sectors)
  2  SeekError     (0=Okay, 1=Seek error)     (followed by Error Byte)
  1  Spindle Motor (0=Motor off, or in spin-up phase, 1=Motor on)
  0  Error         Invalid Command/parameters (followed by Error Byte)
```
If the shell is closed, bit4 is automatically reset to zero after reading stat
with the Nop command. No other command resets that bit.<br/>
If stat bit0 or bit2 is set, the normal response(s) and interrupt(s) are not
sent. An error cause occurs instead, and an error byte is sent as second
response byte, with the following values:<br/>
```
  ___These values appear in the FIRST response; with stat.bit0 set___
  10h - Invalid Sub_function (for command 19h), or invalid parameter value
  20h - Wrong number of parameters
  40h - Invalid command (or ReadN/ReadS: disc denied, or not yet checked)
  80h - Cannot respond yet (eg. required info was not read from disk yet)
           (namely, TOC not-yet-read or so)
           (also appears if no disk inserted at all)
  ___These values appear in the SECOND response; with stat.bit2 set___
  04h - Seek or read failed, no usable sector header (SeekL, ReadN, ReadS, GetQ)
  10h - No focus, spindle speed or Subchannel Q (eg. seek beyond end of disc)
  20h - SetSession reached a lead-out
  40h - Seek failed, target not found in Subchannel Q (SeekP, SetSession, GetQ)
  ___These values appear even if no command was sent; with stat.bit2 set___
  08h - Drive door became opened
```
80h appears on some commands when the disk is missing, when the shell is open, or
when the drive unit is disconnected from the mainboard. These commands are
02h..09h, 0Bh..0Dh, 10h..16h, 1Ah, 1Bh, and 1Dh. The error comes before the
parameter values are checked, so Setloc or GetTD with invalid values get 80h
instead of 10h. With the shell closed and no disk, 1Ah (GetID) has its own error,
see there. Init and ReadTOC succeed in both cases, with the second response less
than 1 ms after the first, and the motor stays off.<br/>
With the shell closed, the drive first searches for a disk after power-up or
command 1Ch. The commands do not give this error during the search, which took
more than 3 seconds on an SCPH-5501.<br/>

When the shell is opened while the disc is spinning, the error cause is triggered
regardless of whether a command was executing or not. When this happens, the
Seek/Play/Read bits are cleared in the status register, and the shell open and seek
error bits (bit4 and bit2) are set. The motor bit is cleared a bit later, once the
drive has stopped. The error byte in the error cause is set to 08h.<br/>
There is no such error if the drive was already stopped, or if the disc was not
identified yet. During ReadTOC, most firmware versions send the second response
instead of the error (taken from the firmware code, not tested).<br/>

Some games send a Stop command before changing discs, but others just wait for the
user to open the shell, causing the disc to stop. The game can then send Nop commands,
looping until bit 4 is cleared to detect when the new disc has been inserted.<br/>

#### Stat Seek/Play/Read bits
At most one of the three Seek/Play/Read bits is set at a time. During Seek, only
the seek bit is set, and Read or Play doesn't get set until seek completion.
That is important for Gran Turismo 1, which checks for seek completion by
waiting for READ to get set, rather than waiting for SEEK to get cleared.<br/>

#### Nop - Command 01h --\> acknowledge(stat)
Returns stat, like many other commands. It also resets the shell open flag for
the following commands, unless the shell is still opened. No other command does
that.<br/>
In Sony's libcd, the command is named "CdlNop", in the belief
that it does nothing other than returning stat. That ignores its special shell
open reset feature.<br/>

#### Getparam - Command 0Fh --\> acknowledge(stat,mode,null,file,channel)
Returns stat (see Nop above), mode (see Setmode), a null byte (always 00h),
and file/channel filter values (see Setfilter).<br/>

#### GetlocL - Command 10h --\> acknowledge(amm,ass,asect,mode,file,channel,sm,ci)
Retrieves 4-byte sector header, plus 4-byte subheader of the current sector.
GetlocL can be sent during active Read commands. However, its acknowledge
response can't be received until any pending Read data ready causes are
acknowledged.<br/>
The data ready handler receives the sector that was the newest one when its
interrupt was raised, while the GetlocL command returns the header and
subheader of the newest sector decoded so far. Note: If the returned sector
number is bigger than the one the handler expected next, sectors have been
skipped (see "CDROM Incoming Data / Buffer Overrun Timings").<br/>
GetlocL fails with error code 80h when playing Audio CDs, or Audio Tracks on
Data CDs. These errors occur because Audio sectors don't have any
header/subheader. Equivalent data is stored in Subchannel Q instead, and can be
read with GetlocP.<br/>
GetlocL also fails with error code 80h when the drive is in Seek phase, such as
shortly after a new ReadN/ReadS command. In that case one can retry issuing
GetlocL until it passes, ie. until the seek has completed. During Seek, the
drive seems to decode only Subchannel position data, but no header/subheader
data. Accordingly, GetlocL won't work during Seek, but GetlocP does.<br/>
After a Pause or a SeekL, GetlocL does work: the drive stays at the place by going
over the same 8 to 10 sectors again and again, and decodes their headers on each
pass. The sector returned is one from about 8 before to 3 after the last one
received (or the target of the SeekL). After a SeekP it fails with error code 80h
until the next SeekL or Read. After a Stop, it keeps returning the last header
(measured on SCPH-7001 and SCPH-9002). Star Ixiom and Ballerburg rely on GetlocL
after a Pause.<br/>

#### GetlocP - Command 11h - acknowledge(track,index,mm,ss,sect,amm,ass,asect)
Retrieves 8 bytes of position information from Subchannel Q with ADR=1. Mainly
intended for displaying the current audio position during Play. All results are
in BCD.<br/>
```
  track:  track number (AAh=Lead-out area) (FFh=unknown, toc, none?)
  index:  index number (Usually 01h)
  mm:     minute number within track (00h and up)
  ss:     second number within track (00h to 59h)
  sect:   sector number within track (00h to 74h)
  amm:    minute number on entire disk (00h and up)
  ass:    second number on entire disk (00h to 59h)
  asect:  sector number on entire disk (00h to 74h)
```
Note: GetlocP is also used for reading the LibCrypt protection data:<br/>
[CDROM Protection - LibCrypt](cdromformat.md#cdrom-protection-libcrypt)<br/>

#### GetTN - Command 13h --\> acknowledge(stat,first,last) ;BCD
Get first track number, and last track number in the TOC of the current
Session. The number of tracks in the current session can be calculated as
(last-first+1). The first track number is usually 01h in the first (or only)
session, and "last track of previous session plus 1" in further sessions.<br/>

#### GetTD - Command 14h,track --\> acknowledge(stat,mm,ss) ;BCD
For a disk with NN tracks, parameter values 01h..NNh return the start of the
specified track. Parameter value 00h returns the end of the last track.
Parameter values bigger than NNh return error code 10h. Non-BCD parameter
values also return error code 10h.<br/>
The GetTD values are relative to Index=1 and are rounded down to second
boundaries. For example, if track=N Index=0 starts at 12:34:56, and Track=N
Index=1 starts at 12:36:56, then GetTD(N) will return 12:36. The sector number
is truncated, and the Index=0 region is skipped.<br/>

#### GetQ - Command 1Dh,adr,point --\> acknowledge(stat) --\> complete(10bytesSubQ,peak\_lo)
```
  Caution: Supported only in BIOS version vC1 and up. Not supported in vC0.
  Caution: When unsupported, Parameter Fifo isn't cleared after the command.
```
Reads 10 bytes from Subchannel Q in Lead-In (see CDROM Subchannels chapter for
details). GetQ reads the exact MM:SS:FF address of the point'ed Track from the
disk. GetTD only reads a memorized MM:SS value from RAM. GetQ is slower than
GetTD, due to the disk access.<br/>
With ADR=1, point can be any point number for ADR=1 in Lead-in (eg.
01h..99h=Track N, A2h=Lead-Out). The returned 10 bytes are raw SubQ data. They
start with the ADR/Control value, of which the lower 4bits are always
ADR=1.<br/>
The 11th returned byte is the Peak LSB. This is similar to Play+Report, but in
this case only the LSB is transferred, which is apparently a bug in CDROM BIOS.
The programmer probably wanted to send 10 bytes without peak, or 12 bytes with
full peak. The peak wouldn't be too useful, as it should always be zero during
Lead-In, but some discs do seem to return non-zero values, for unknown
reasons.<br/>
Aside from ADR=1, a value of ADR=5 can be used on multisession disks (eg. with
point B0h, C0h). It is not known if any other ADR values can be used. ADR=3
(ISRC) is usually not in the Lead-In. ADR=2 (EAN) may be in the Lead-In, but one
may need to specify point equal to the first EAN byte.<br/>
If the ADR/Point combination isn't found, then a timeout occurs. To avoid this, use
GetTN to see which tracks/points exist. The acknowledge is sent as usual, but
errors replace the complete response (measured on SCPH-9002):<br/>
```
  Drive was playing:  error(86h,40h) at the timeout
  Otherwise:          error(06h,04h) after about 8 seconds, motor switched off
                       (or error(06h,40h) if the last seek was SeekP)
                      error(04h,40h) after about 10 seconds
```
When playing near the end of the disc before, the timeout came after 17.6 seconds
(one test).
In the firmware (vC1 to vC3), the timeout is about 10 seconds, and only the time in
the Lead-In counts. Reportedly the timeout occurs after circa 6 seconds.<br/>
After the timeout, the command starts playing track 1. If track 1 is a data track,
then it may get read instead, with data ready for each sector, or another error may
follow (seen on SCPH-9002).<br/>
Note: GetQ sends scratch noise to the SPU while seeking to the Lead-In area.<br/>

#### GetID - Command 1Ah --\> acknowledge(stat) --\> complete/error (stat,flags,type,atip,"SCEx")
```
  Drive Status           1st Response   2nd Response
  Door Open              error(11h,80h)  N/A
  Spin-up                error(01h,80h)  N/A
  Detect busy            error(03h,80h)  N/A
  No Disk                acknowledge(stat)     error(08h,40h, 00h,00h, 00h,00h,00h,00h)
  Audio Disk             acknowledge(stat)     error(0Ah,90h, 00h,00h, 00h,00h,00h,00h)
  Unlicensed:Mode1       acknowledge(stat)     error(0Ah,80h, 00h,00h, 00h,00h,00h,00h)
  Unlicensed:Mode2       acknowledge(stat)     error(0Ah,80h, 20h,00h, 00h,00h,00h,00h)
  Unlicensed:Mode2+Audio acknowledge(stat)     error(0Ah,90h, 20h,00h, 00h,00h,00h,00h)
  Debug/Yaroze:Mode2     acknowledge(stat)     complete(02h,00h, 20h,00h, 20h,20h,20h,20h)
  Licensed:Mode2         acknowledge(stat)     complete(02h,00h, 20h,00h, 53h,43h,45h,4xh)
  Modchip:Audio/Mode1    acknowledge(stat)     complete(02h,00h, 00h,00h, 53h,43h,45h,4xh)
```
The values shown above are typically received when issuing GetID shortly after
power-up. The status byte (ie. the first byte in the responses) may differ in
some cases. Shortly after the detect-busy phase, the seek-busy flag (bit6) may
be set. After issuing commands like Play/Read/Stop, bit7,6,5,1 may differ.<br/>
The meaning of the separate 2nd response bytes is:<br/>
```
  1st byte: stat  (as usual, but with bit3 set if bit7 or bit6 of 2nd byte is set)
  2nd byte: flags (bit7=denied, bit4=audio... or reportedly import, uh?)
    bit7: Licensed (0=Licensed Data CD, 1=Denied Data CD or Audio CD)
    bit6: Missing  (0=Disk Present, 1=Disk Missing)
    bit4: Audio CD (0=Data CD, 1=Audio CD) (always 0 when Modchip installed)
  3rd byte: Disk type (from TOC Point=A0h) (eg. 00h=Audio or Mode1, 20h=Mode2)
  4th byte: Usually 00h (or 8bit ATIP from Point=C0h, if session info exists)
    that 8bit ATIP value is taken from the middle 8bit of the 24bit ATIP value
  5th-8th byte: SCEx region (eg. ASCII "SCEE" = Europe) (0,0,0,0 = Unlicensed)
```
The fourth letter of the "SCEx" string contains region information: "SCEI"
(Japan/NTSC), "SCEA" (America/NTSC), "SCEE" (Europe/PAL). The "SCEx" string is
displayed in the intro, and the PSX refuses to boot if it doesn't match up for
the local region.<br/>
With a modchip installed, the same response is sent for Mode1 and Audio disks.
The exception is Audio disks with very short TOCs (eg. singles), because SCEX
reading is aborted immediately after reading all TOC entries on Audio disks.
Whether a disk is Audio or Mode1 can be checked by examining Subchannel Q
ADR/Control.Bit6 (eg. via command 19h,60h,50h,00h).<br/>
Yaroze returns "SCEA" for SCEA discs. For SCEI,SCEE,SCEW discs it returns four
ASCII spaces (20h).<br/>



##   CDROM - CD Audio Commands
To play CD-DA Audio CDs, init the following SPU Registers: CD Audio Volume,
Main Volume, and SPU Control Bit0. Then send Demute command, and Play command.<br/>

#### Mute - Command 0Bh --\> acknowledge(stat)
Turn off audio streaming to SPU (affects both CD-DA and XA-ADPCM).<br/>
Even when muted, the CDROM controller is internally processing audio sectors.
This can be seen in 1F801800h.Bit2, which works as usual for XA-ADPCM. Muting is
just forcing the CD output volume to zero.<br/>
Mute is used by Dino Crisis 1 to mute noise during modchip detection.<br/>

#### Demute - Command 0Ch --\> acknowledge(stat)
Turn on audio streaming to SPU (affects both CD-DA and XA-ADPCM). The Demute
command is needed only if one has formerly used the Mute command. By default,
the PSX is demuted after power-up, and is demuted after cdrom-booting. The Reset
command demutes, too. The Init command does not (measured on SCPH-5501, SCPH-7001
and SCPH-9002, by reading the mute flag in the HC05's RAM, 040h.Bit1).<br/>

#### Play - Command 03h (,track) --\> acknowledge(stat) --\> optional data ready(report bytes)
Starts CD Audio Playback. The track parameter is optional. For a disk with N
songs:<br/>

- Parameters 1..N start the selected track.<br/>
- Parameters N+1..99h start the last track (measured on SCPH-9002).<br/>
- With no parameter, or with 00h, play starts at the Setloc position if there
was a pending unprocessed Setloc. Otherwise it starts at the current location,
eg. the last point seeked, or the current location of the current song if it was
already playing.<br/>

Sending Setloc and Play again with the same position, while the drive is still
seeking there, doesn't start the seek over. K-1 Grand Prix sends Setmode,
Setloc, Play and two Nops every 5 ms until a Nop has the play bit. With that, an
SCPH-9002 started playing after 65 ms, with the seek bit set in the meantime.<br/>

The motor is switched off automatically when Play reaches the end of the disk,
and end(stat) is generated (with stat.bit7 cleared).<br/>
The track parameter seems to be ignored when sending Play shortly after
power-up (ie. when the drive hasn't yet read the TOC).<br/>
===<br/>
"Play is almost identical to CdlReadS, believe it or not. The main difference
is that this does not trigger a completed read IRQ. CdlPlay may be used on data
sectors. However, all sectors from data tracks are treated as 00, so no sound
is played. As CdlPlay is reading, the audio data appears in the sector buffer,
but is not reliable. Game Shark "enhancement CDs" for the 2.x and 3.x versions
used this to get around the PSX copy protection."<br/>
It is unclear what the sector buffer in this quote is, and whether it is in the
SPU. It is also unclear what the 2.x and 3.x versions are.<br/>

#### Forward - Command 04h --\> acknowledge(stat) --\> optional data ready(report bytes)
#### Backward - Command 05h --\> acknowledge(stat) --\> optional data ready(report bytes)
After sending the command, the drive is in fast forward/backward mode, skipping
every few sectors. The skipping rate is fixed: it doesn't increase after some
seconds. However, it increases as long as the command is sent again and
again.<br/>
The sound becomes non-continuous, and also rather very silent, muffled, and
almost inaudible. That makes it rather useless, unless it's combined with a
track/minute/second display.<br/>
To terminate forward/backward, send a new Play command with no parameters, so
play starts at the "searched" location. Backward automatically switches to Play
when reaching the beginning of Track 1. Forward automatically stops the drive
motor with end(stat) when reaching the end of the last track.<br/>
Forward/Backward work only if the drive was in Play state, and only if Play had
already started (ie. not shortly/immediately after a Play command). If the drive
was not in Play state, then error(stat+1,80h) occurs.<br/>

#### Setmode bits used for Play command
During Play, only bits 7,2,1 of Setmode are used. All other Setmode bits are
ignored, including bit0: during Play the drive is in CD-DA mode,
regardless of that bit. The exception is data tracks. There the firmware switches
the decoder to CD-ROM mode and mutes the CD-DA output, so Play is silent (taken
from the firmware, vC0 to vC3, not tested).<br/>
Bit7 (double speed) should be usually off, although it can be used for a fast
forward effect (with audible output). Bit2 (report) activates an optional
interrupt for Play, Forward, and Backward commands (see below). Bit1
(autopause) pauses play at the end of the track.<br/>

#### Report --\> data ready(stat,track,index,mm/amm,ss+80h/ass,sect/asect,peaklo,peakhi)
With report enabled via Setmode, the Play, Forward, and Backward commands
repeatedly generate data ready interrupts, with eight bytes response length. The
interrupt isn't generated on all sectors. The response changes between absolute
time and time within current track. The latter is indicated by bit7 of
ss:<br/>
```
  amm/ass/asect are returned on asect=00h,20h,40h,60h   ;-absolute time
  mm/ss+80h/sect are returned on asect=10h,30h,50h,70h  ;-within current track
  (or, in case of read errors, report may be returned on other asect's)
```
After a read error, vC1 and up send the report on the next good asect, and vC0
skips it (taken from the firmware, not tested). During Forward and Backward, there
is a report for every asect that is received while no other cause is pending. It
contains absolute time on even asect's, and time within the current track on odd
ones (measured on a SCPH-9002; the firmware does the same in vC0 to vC3).<br/>
The last two response bytes (peaklo,peakhi) contain the Peak value, as received
from the CXD2510Q Signal Processor. That is an unsigned absolute peak level in
the lower 15bit, and an L/R flag in the upper bit.<br/>
The L/R bit is toggled after each SUBQ read. The PSX reads SUBQ in every frame,
but Report mode usually forwards SUBQ only every 10 frames. So L/R will stay
stuck in one setting, but may toggle after one second, ie. after 75 frames. The
peak is also reset after each read, so 9 of the 10 frames are lost.<br/>
Note: Report mode affects only CD Audio (not Data, nor XA-ADPCM sectors).<br/>

#### AutoPause --\> end(stat)
Autopause can be enabled/disabled via Setmode.bit1:<br/>
```
  Setmode.bit1=1: AutoPause=On  --> Issue end(stat) and PAUSE at end of TRACK
  Setmode.bit1=0: AutoPause=Off --> Issue end(stat) and STOP at end of DISC
```
End of Track is determined by sensing a track number transition in SubQ
position info. After autopause, the disc stays at the end of the old track, not
at the beginning of the next track. Trying to resume playing by sending a new
Play command without new Seek/Setloc command will therefore instantly pause
again.<br/>
Caution: SubQ track transitions may pause instantly when accidentally starting
to play at the end of the previous track rather than at the beginning of the
desired track. This might happen due to seek inaccuracies. For example, GetTD
rounds down TOC entries from MM:SS:FF to MM:SS:00, which may be off by 0.99
seconds. This error should usually be compensated by the leading 2-second
pregap/index0 region at the beginning of each track. However, a few .CUE sheet
files lack both PREGAP and INDEX 00 entries on audio tracks, which might cause
problems with autopause.<br/>
AutoPause is used by Rayman and Tactics Ogre.<br/>

#### Playing XA-ADPCM Sectors (compressed audio data)
Aside from normal uncompressed CD Audio disks, the PSX can also play XA-ADPCM
compressed sectors. XA-ADPCM sectors are organized in Files (not in tracks),
and are "played" with Read command (not Play command).<br/>
To play XA-ADPCM, initialize the SPU for CD Audio input (as described above),
enable ADPCM via Setmode, then select the sector via Setloc, and issue a Read
command (typically ReadS).<br/>
XA-ADPCM sectors are interleaved, ie. only each Nth sector should be played.
"N" depends on the Motor Speed, mono/stereo format, and sample rate.<br/>
If the "other" sectors contain XA-ADPCM data too, then the Setfilter command
(and XA-Filter enable flag in Setmode) must be used to select the desired
sectors. If the "other" sectors contain code or data (eg. MDEC video data) that
should be sent to the CPU, then SetFilter isn't required to be enabled. Enabling
it anyway shouldn't disturb reading.<br/>
If XA-ADPCM (and/or XA-Filter) is enabled via Setmode, then data ready is generated
only for non-ADPCM sectors.<br/>
The Setmode sector-size selection does not matter for forwarding XA-ADPCM
sectors to the SPU. The hardware always decompresses all 900h bytes.<br/>



##   CDROM - Test Commands
[CDROM - Test Commands - Version, Switches, Region, Chipset, SCEx](#cdrom-test-commands-version-switches-region-chipset-scex)<br/>
[CDROM - Test Commands - Test Drive Mechanics](#cdrom-test-commands-test-drive-mechanics)<br/>
[CDROM - Test Commands - Prototype Debug Transmission](#cdrom-test-commands-prototype-debug-transmission)<br/>
[CDROM - Test Commands - Read/Write Decoder RAM and I/O Ports](#cdrom-test-commands-readwrite-decoder-ram-and-io-ports)<br/>
[CDROM - Test Commands - Read HC05 SUB-CPU RAM and I/O Ports](#cdrom-test-commands-read-hc05-sub-cpu-ram-and-io-ports)<br/>



##   CDROM - Test Commands - Version, Switches, Region, Chipset, SCEx
#### 19h,20h --\> acknowledge(yy,mm,dd,ver)
Indicates the date (Year-month-day, in BCD format) and version of the HC05
CDROM controller BIOS. Known/existing values are:<br/>
```
  (unknown)        ;DTL-H2000 (with SPC700 instead of HC05)
  94h,09h,19h,C0h  ;PSX (PU-7)               19 Sep 1994, version vC0 (a)
  94h,11h,18h,C0h  ;PSX (PU-7)               18 Nov 1994, version vC0 (b)
  94h,11h,28h,01h  ;PSX (DTL-H2000)          28 Nov 1994, version v01 (debug)
  95h,05h,16h,C1h  ;PSX (LATE-PU-8)          16 May 1995, version vC1 (a)
  95h,07h,24h,C1h  ;PSX (LATE-PU-8)          24 Jul 1995, version vC1 (b)
  95h,07h,24h,D1h  ;PSX (LATE-PU-8,debug ver)24 Jul 1995, version vD1 (debug)
  96h,08h,15h,C2h  ;PSX (PU-16, Video CD)    15 Aug 1996, version vC2 (VCD)
  96h,08h,18h,C1h  ;PSX (LATE-PU-8,yaroze)   18 Aug 1996, version vC1 (yaroze)
  96h,09h,12h,C2h  ;PSX (PU-18) (japan)      12 Sep 1996, version vC2 (a.jap)
  97h,01h,10h,C2h  ;PSX (PU-18) (us/eur)     10 Jan 1997, version vC2 (a)
  97h,08h,14h,C2h  ;PSX (PU-20)              14 Aug 1997, version vC2 (b)
  98h,06h,10h,C3h  ;PSX (PU-22)              10 Jun 1998, version vC3 (a)
  99h,02h,01h,C3h  ;PSX/PSone (PU-23, PM-41) 01 Feb 1999, version vC3 (b)
  A1h,03h,06h,C3h  ;PSone/late (PM-41(2))    06 Jun 2001, version vC3 (c)
  (unknown)        ;PS2,   xx xxx xxxx, late PS2 models...?
```

#### 19h,21h --\> acknowledge(flags)
Returns the current status of the POS0 and DOOR switches.<br/>
```
  Bit0   = HeadIsAtPos0 (0=No, 1=Pos0)
  Bit1   = DoorIsOpen   (0=No, 1=Open)
  Bit2   = EjectButtonOrOutSwOrSo? (DTL-H2000 only) (always 0 on retail)
  Bit3-7 = AlwaysZero
```
Bit0 follows the motor: it reads 0 while the disc spins and when Stop
completes, then 1 within about 200ms after that (the head returns to POS0) and
stays set while the drive is stopped. Init spins the drive back up and clears
it, and it stays clear during Pause, where the motor keeps running.<br/>

#### 19h,22h --\> acknowledge("for Europe")
```
  Caution: Supported only in BIOS version vC1 and up. Not supported in vC0.
```
Indicates the region that the console is to be used in:<br/>
```
  error(11h,10h)      --> NTSC, Japan (vC0)         --> requires "SCEI" discs
  acknowledge("for Europe") --> PAL, Europe               --> requires "SCEE" discs
  acknowledge("for U/C")    --> NTSC, North America       --> requires "SCEA" discs
  acknowledge("for Japan")  --> NTSC, Japan / NTSC, Asia  --> requires "SCEI" discs
  acknowledge("for NETNA")  --> Region-free yaroze version--> requires "SCEx" discs
  acknowledge("for US/AEP") --> Region-free debug version --> accepts unlicensed CDRs
```
The CDROMs must contain a matching SCEx string accordingly.<br/>
The string "for Europe" does also suggest 50Hz PAL/SECAM video hardware.<br/>
The Yaroze accepts any normal SCEE,SCEA,SCEI discs, plus special SCEW discs.<br/>

#### 19h,23h --\> acknowledge("CXD2940Q/CXD1817Q/CXD2545Q/CXD1782BR") ;Servo Amplifier
#### 19h,24h --\> acknowledge("CXD2940Q/CXD1817Q/CXD2545Q/CXD2510Q")  ;Signal Processor
#### 19h,25h --\> acknowledge("CXD2940Q/CXD1817Q/CXD1815Q/CXD1199BQ") ;Decoder/FIFO
```
  Caution: Supported only in BIOS version vC1 and up. Not supported in vC0.
```
Indicates the chipset that the CDROM controller is intended to be used with.
The strings aren't always precisely correct:<br/>

- CXD1782BR is actually CXA1782BR, ie. CXA, not CXD.<br/>
- CXD1199BQ chips exist on PU-7 boards, but later PU-8 boards actually use
CXD1815Q.<br/>
- CXD1817Q is actually CXD1817R.<br/>
- Newer PSones are using CXD2938Q or possibly CXD2941R chips, but nothing called
CXD2940Q.<br/>

Note: Yaroze responds with CXD1815BQ instead of CXD1199BQ (but not with CXD1815Q).<br/>

#### 19h,04h --\> acknowledge(stat) ;Read SCEx string (and force motor on)
Resets the total/success counters to zero, and then tries to read the SCEx
string from the current location. The SCEx is stored only in the Lead-In area.
If the drive head is elsewhere, the command will usually not find any strings,
unless a modchip is permanently simulating SCEx strings.<br/>
This is a raw test command: the successful or unsuccessful results do not
lock/unlock the disk. The results can be read with command 19h,05h, which will
terminate the SCEx reading. They can also be read from RAM with command
19h,60h,lo,hi, which doesn't stop reading. Wait 1-2 seconds before expecting
any results.<br/>
Note: Like 19h,00h, this command forces the drive motor to spin at standard
speed, synchronized with the data on the disk. It works even if the shell is
open, but the motor stops spinning after a while if the drive is empty.<br/>

#### 19h,05h --\> acknowledge(total,success)  ;Get SCEx Counters
Returns the total number of "Sxxx" strings received, where at least the first
byte did match, and the number of full "SCEx" strings, where all bytes did
match. Typically, the values are "01h,01h" for Licensed PSX Data CDs, or
"00h,00h" for disk missing, unlicensed data CDs, Audio CDs.<br/>
The counters are reset to zero, and SCEx receive mode is active for a few
seconds after booting a new disk. This happens on power up, on closing the drive
door, on sending a Reset command, and on sub\_function 04h. The disk is unlocked
if the "success" counter is nonzero. The only exception is sub\_function 04h,
which updates the counters, but does not lock/unlock the disk.<br/>



##   CDROM - Test Commands - Test Drive Mechanics
Signal Processor and Servo Amplifier<br/>

#### 19h,50h,msb[,mid,[lsb[,xlo]]] --\> acknowledge(stat)
Sends an 8bit/16bit/24bit command to the hardware, depending on number of
parameters:<br/>
```
  1 byte  --> send CX(Xx)       ;short 8bit command
  2 bytes --> send CX(Xxxx)     ;longer 16bit command
  3 bytes --> send CX(Xxxxxx)   ;full 24bit command
  4 bytes --> send CX(Xxxxxxxx) ;extended 32bit command (BIOS vC3 only)
  4..15 bytes: acts same as max (3 or 4 bytes) (extra bytes are ignored)
  0 bytes or more than 15 bytes: generates an error
```

#### 19h,51h,msb[,mid,[lsb]] --\> acknowledge(stat,hi,lo)  ;BIOS vC2/vC3 only
Supported by newer CDROM BIOSes only (those that use CXD2545Q or newer chips).<br/>
Works same as 19h,50h, but does additionally receive a response.<br/>
The command always sends a 24bit CX(Xxxxxx) command, but it doesn't verify the
number of parameter bytes. When using more than 3 bytes, extra bytes are
ignored. When using less than 3 bytes, garbage is appended, namely the bytes that
earlier commands have left in the parameter buffer. That is somewhat
valid because 8bit/16bit commands can be padded to 24bit size by appending
"don't care" bits.<br/>
The command can be used to send any CX(..) command, but it makes sense only for
the get-status commands, see the "19h,51h,39h,xxh" description below.<br/>

#### 19h,51h,39h,xxh --\> acknowledge(stat,hi,lo)  ;BIOS vC2/vC3 only
Supported by newer CDROM BIOSes only (those that use CXD2545Q or newer chips).<br/>
Sends CX(39xx) to the hardware, and receives a response. The response.hi byte
is usually 00h for 8bit responses, or 00h..01h for 9bit responses. For
example, this can be used to dump the Coefficient RAM.<br/>

#### 19h,03h --\> acknowledge(stat) ;force motor off
Forces the motor to stop spinning (ignored during spin-up phase).<br/>

#### 19h,17h --\> acknowledge(stat) ;force motor on, clockwise, super-fast
#### 19h,01h --\> acknowledge(stat) ;force motor on, anti-clockwise, super-fast
#### 19h,02h --\> acknowledge(stat) ;force motor on, anti-clockwise, super-fast
#### 19h,10h --\> acknowledge(stat) ;force motor on, anti-clockwise, super-fast
#### 19h,18h --\> acknowledge(stat) ;force motor on, anti-clockwise, super-fast
Forces the drive motor to spin at maximum speed, which is much faster than
normal or double speed. The direction is normal (clockwise) or reversed
(anti-clockwise). The commands work even if the shell is open. They do not try
to synchronize the motor with the data on the disk, and thus work even if no
disk is inserted.<br/>
The effect of 19h,10h is uncertain: the firmware (vC0 to vC3) switches the laser
off and sends CX(00), CX(20) and CX(E0), which turn off focus, tracking, sled and
spindle motor.<br/>

#### 19h,00h --\> acknowledge(stat) ;force motor on, clockwise (even if shell open)
This command seems to have effect only if the drive motor was off. If it was
off, it fills the TOC entries in RAM with FFh, and seeks to the beginning of the
TOC at 98:30:00 or so (where minute=98 means minus two). From that location, it
follows the spiral on the disk, although it does occasionally jump back some
seconds. After clearing the TOC, the command does not write new data to the TOC
buffer in RAM.<br/>
Note: Like 19h,04h, this command forces the drive motor to spin at standard
speed, synchronized with the data on the disk. It works even if the shell is
open, but the motor stops spinning after a while if the drive is empty.<br/>

#### 19h,11h --\> acknowledge(stat) ;Move Lens Up (leave parking position)
#### 19h,12h --\> acknowledge(stat) ;Move Lens Down (enter parking position)
#### 19h,13h --\> acknowledge(stat) ;Move Lens Outwards (away from center of disk)
#### 19h,14h --\> acknowledge(stat) ;Move Lens Inwards (towards center of disk)
Moves the laser lens. The inwards/outwards commands move only the lens. Unlike
for Seek commands, the overall laser unit remains in place.<br/>

#### 19h,15h - if motor on: move head outwards + inwards + motor off
Moves the drive head to outer-most and inner-most position. The drive doesn't
have a switch that tells the controller when it has reached the outer-most
position, so it will forcefully hit against the outer edge. Using this command
too often may destroy the drive mechanics.<br/>
Note: The same destructive hit-outer-edge effect happens when using Setloc/Seek
with too large values (like minute=99h).<br/>

#### 19h,16h --\> acknowledge(stat) ;Unknown / makes some noise if motor is on
#### 19h,19h --\> acknowledge(stat) ;Unknown / no effect
#### 19h,1Ah --\> acknowledge(stat) ;Unknown / makes some noise if motor is on
19h,16h sends CX(23), which moves the sled inwards. 19h,19h sends CX(25), which
turns on the tracking and sled servos. This is the normal state while the disc is
spinning, so there is no visible effect. 19h,1Ah sends CX(21), which turns the
tracking servo off and leaves the sled servo on. None of these commands stops by
itself (taken from the firmware, vC0 to vC3, not tested).<br/>

#### 19h,06h,new --\> acknowledge(old) ;Adjust balance in RAM, and apply it via CX(30+n)
#### 19h,07h,new --\> acknowledge(old) ;Adjust gain in RAM, and apply it via CX(38+n)
#### 19h,08h,new --\> acknowledge(old) ;Adjust balance in RAM only
These commands are supported only by older CDROM BIOS versions (those with
CXA1782BR Servo Amplifier).<br/>
Later BIOSes will respond with error(11h,20h) when trying to use these commands
(because CXD2545Q and later Servo Amplifiers don't support the CX(30/38+n)
commands).<br/>



##   CDROM - Test Commands - Prototype Debug Transmission
#### Serial Debug Messages
Older CDROM BIOSes support debug message transmission via serial bus, using the
lower 3bit of the HC05 "databus" combined with the so-called "ROMSEL" pin. That
name apparently doesn't refer to Read-Only-Memory, but rather to something like
Runtime-Output-Message.<br/>
Data is transferred in 24bit units: 8bit command/index from HC05, followed by
16bit data to/from HC05. Bigger messages are divided into multiple such 24bit
snippets.<br/>
There are no connectors for external debug hardware on any PSX mainboards, so
this feature seems to date back to prototypes. The test commands below are gone
from the vC2 version of 12 Sep 1996 on, and the rest of the code from the version
of 10 Jan 1997 on. The Video CD version (15 Aug 1996) still has all of it. From 12
Sep 1996 on, the firmware uses "ROMSEL" as "SCLK", the clock for receiving status
info from the new CXD2545Q chips.<br/>

#### 19h,30h,index,dat1,dat2 --\> acknowledge(stat) ;Prototype/Debug stuff
#### 19h,31h,dat1,dat2 --\> acknowledge(stat) ;Prototype/Debug stuff
#### 19h,4xh,index --\> acknowledge(dat1,dat2) ;Prototype/Debug stuff
These functions are supported on older CDROM BIOS only; later BIOSes respond with
error(11h,10h).<br/>
The functions do not affect the CDROM operation. They simply allow to transfer
data between Main CPU and external debug hardware.<br/>
Sub functions 30h and 31h may fail with error(11h,80h) when receiving wrong
signals on the serial input line.<br/>
Sub function "4xh" value can be 40h..4Fh (don't care).<br/>

#### Error Debug Messages
Alongside error causes, these BIOSes also send information via the
above serial bus, unless the previous message is still being sent. The error info
is divided into multiple 8bit+16bit snippets,
and contains error code, stat, mode, an internal drive state byte, current SubQ
position, and most recently issued command.<br/>



##   CDROM - Test Commands - Read/Write Decoder RAM and I/O Ports
Caution: Below commands 19h,71h..76h are supported only in BIOS version vC1 and
up. Not supported in vC0.<br/>

#### 19h,71h,index --\> acknowledge(databyte) ;Read single register
index can be 00h..1Fh. Bigger values are mirrored to "index AND 1Fh".<br/>
Reading index 12h (HSTPRM) takes a byte out of the empty parameter FIFO, and the
next command then loses its first parameter byte. Clear the parameter FIFO
(HCLRCTL.CLRPRM) after reading it. Without that, a following 19h,71h,13h runs as
19h,13h, and 19h,71h,33h as 19h,33h, which returns an error.<br/>
Aside from returning a value, the commands seem to have side effects, like
moving the drive head when a disk is inserted. Return values are usually:<br/>
```
  index     value
  00h       04h      ;04h=empty, 8Eh=licensed, 24h=audio
  01h       [0B1h]   ;DCh=empty/licensed, DDh=audio
  02h       00h
  03h       00h          ;or variable when disk inserted
  04h       00h
  05h       80h          ;or 86h or 89h when disk inserted
  06h       C0h          ;E0h on SCPH-1000
  07h       02h
  08h       8Ah
  09h       C0h
  0Ah       00h
  0Bh       C0h
  0Ch       [1F2h]
  0Dh       [1F3h]
  0Eh       00h          ;or 8Eh or E6h when disk inserted    ;D4h/audio
  0Fh       00h          ;or sometimes 01h when disk inserted ;50h/audio
  10h       C0h
  11h       E0h
  12h       00h          ;71h was also reported
  13h       19h          ;command register, holds the Test command itself
  14h       FFh
  15h..1Fh  C0h-filled        ;or 17h --> DEh
```

#### 19h,72h,index,databyte --\> acknowledge(stat) ;Write single register
```
  ;other response on param xx16h,xx18h with xx>00h
```

#### 19h,73h,index,len --\> acknowledge(databytes...) ;Read multiple registers (bugged)
#### 19h,74h,index,len,databytes --\> acknowledge(stat) ;Write multiple registers (bugged)
Same as read/write single register, but trying to transfer multiple registers
at once.<br/>
BUG: The transfer should range from 00h to len-1, but the loop counter is left
uninitialized. It is X=48h (aka "command number 19h-minus-1-mul-3") instead of
X=00h. This is fixed in BIOS version vC3. The bug causes the function to
read/write garbage at index 48h..FFh. It then wraps to 00h and does the correct
intended transfer. Before that, 19h,73h has read all decoder registers, and has
overwritten the last eight bytes of RAM (238h..23Fh). 19h,74h has written garbage
to all decoder registers.<br/>

#### 19h,75h --\> acknowledge(remain.lo,remain.hi,addr.lo,addr.hi) ;Get Host Xfer Info
Returns a 4-byte value. In my early tests, it returned B1h,CEh,4Ch,01h on the
first day, 2Ch,E4h,95h,D5h on the next day, and 00h,C0h,00h,00h on all following
days. It is not known why the earlier values appeared or where they came
from.<br/>
The first byte seems to be always 00h; regardless of \[1F0h\].<br/>
The second byte seems to be always C0h; regardless of \[1F1h\].<br/>
The third,fourth bytes are \[1F2h,1F3h\].<br/>
Those two bytes are 0Ch,08h after Read commands.<br/>
The firmware (vC1 to vC3) explains this: it reads decoder registers 0Ah..0Dh
(HXFRC and HADRC), stores them at 1F0h..1F3h, and sends them from there. So the
response always matches \[1F0h..1F3h\] (measured on SCPH-1000 to SCPH-9002), and
older contents of that memory don't matter. The upper two bits of the second byte are undefined in the decoder, and
usually set. Before reading, the command disables the sector decoder
(DECCTL=08h).<br/>
```
  The first bytes are NOT affected by:
  destroying [1F0h] via too-many-parameters in command-buffer,
  changes to [1F1h] which may occur after read command (eg. may be 20h)
```

#### 19h,76h,len\_lo,len\_hi,addr\_lo,addr\_hi --\> acknowledge(stat) ;Prepare SRAM Transfer
Prepare Transfer to/from 32K SRAM. The four bytes are written unchanged to the
decoder registers HXFR and HADR (0Ch..0Fh), so len\_hi also contains the control
bits of HXFR-H. Like 19h,75h, the command first disables the sector decoder
(taken from the firmware, vC1 to vC3, not tested).<br/>
After acknowledge, data can be read (same way as sector data after data ready).<br/>



##   CDROM - Test Commands - Read HC05 SUB-CPU RAM and I/O Ports
#### 19h,60h,addr\_lo,addr\_hi --\> acknowledge(data) ;Read one byte from Drive RAM or I/O
Reads one byte from the controller's RAM or I/O area, see the memory map below
for more info.<br/>
Among others, the command allows to read Subchannel Q data, eg. at
\[200h..209h\]. That includes ADR=2/UPC/EAN and ADR=3/ISRC values, which are
suppressed by GetlocP. For example, wait for ADR&lt;\>2, then for ADR=2, then
read the remaining 9 bytes. Because of the delayed IRQs, this works only at
single speed. At double speed one can read only 5 bytes before the values get
overwritten by new data. It is not known if older boards (with 4.00MHz
oscillators) are fast enough to read all 10 SubQ bytes.<br/>

#### CDROM Controller I/O Area and RAM Memory Map
First 40h bytes are I/O ports (as in MC68HC05 datasheet):<br/>
```
  000h 4        FF 7B 00 FF  (other when disk inserted)
  004h 5        11 00 20 20 0C
  009h 1        00 (when disk inserted: changes between 00 or 80)
  00Ah 2        71 00
  00Ch 1        00 (when disk inserted: changes between 00 or 80)
  00Dh 3        20 20 20
  010h 8        02 80 00 60 00 00 99(orBB) 98
  018h 4     changes randomly (even when no disk inserted)
  01Ch 3        40 00 41
  01Fh 1     changes randomly (even when no disk inserted)
  020h 30    20h-filled
  03Eh 2        82h 20h
```
Next 200h bytes are RAM:<br/>
```
  040h 4        08 00 00 00  ;or 98 07 xx 0B when disk inserted ;[40].Bit1=MUTE
  044h 4     00h-filled
  048h 3        40 20 00     ;or 58 71 0F when disk inserted
  04Bh 1     changes randomly (nodisk: 00 or 80 / disk: BFh)
  04Ch 1     Zero (or C0h)
  04Dh 3     MM:SS:FF (beginning of current track MM:SS:00h) (or increasing addr)
  050h 10    Subchannel Q (adjusted position values)
  05Ah 2        ...
  05Ch 1     00h (or 64h)
  05Dh 3     MM:SS:FF (current read address) (sticky address during pause)
  060h 1     increments about 885-910 times a second idle, 840-870 reading
  061h 12    00h-filled ;or else when disk inserted
  06Dh 1        01      ;or 0C when disk inserted
  06Eh 2     SetFilter setting (file,channel)
  070h 16    00h-filled ;or else when disk inserted
  080h 8     00h-filled
  088h 3        03:SS:FF (three, second, fraction)
  08Bh 3        03:SS:FF (three, second, fraction)
  08Eh 2        01 FF (or other values)
  090h 1        00h (or 91h when disk inserted + spinning)
  091h 13    Zero
  09Eh 1        00h (or 01h when disk inserted + spinning)
  09Fh 1     Zero
  0A0h 2     Drive Last Address (DLADR): 23h,09h (23h,5Dh when disk inserted)
  0A2h 7     00h-filled
  0A9h 1        40
  0AAh 4     00h-filled
  0AEh 1        00 (no disk) or 01 (disk) or so
  0AFh 1        00            ;or 06 when disk inserted
  0B0h 7        00 DC 00 02 00 E0 08             ;\or else when disk inserted
  0B7h 1        20         ;Bit5-7=MUTE (CHPCTL) ;
  0B8h 3        DE 00 00                         ;/
  0BBh 1     SetMode setting (mode)
  0BCh 1     \ setting (stat)
  0BDh 3     00h-filled
  0C0h 6     FFh-filled            ;stack...                    ;\
  0C6h 1     Usually DFh           ;sometimes [0EBh and up] are non-FFh, too
  0C7h 15    FFh-filled            ;(depending on disk or commands or so)
  0D6h 1     Usually FDh (or FFh)  ;                            ;
  0D7h 24    FFh-filled                                         ; stack
  0EFh 4     on power-up FFh-filled, other once when disk read  ;
  0F3h 7     changes randomly (even when no disk inserted)      ;
  0FAh 6       2E 3C 2A D6 10 95                                ;/
  100h 2x99  TOC Entries for Start of Track 1..99 (MM:SS)
  1C6h 1     TOC First Track number (usually 01h)
  1C7h 1     TOC Last Track number (usually 01h or higher)
  1C8h 3     TOC Entry for Start of Lead-Out (MM:SS:FF)
  1CBh 2     Zero
  1CDh 1     Depends on disk (01 or 02 or 06) (or 00 when no disk)
  1CEh 1     Zero
  1CFh 1     Depends on disk (NULL minus N*6) (or 00 when no disk)
               (1CDh: distance between sector header and SubQ position, frames)
               (1CFh: focus bias found by the auto adjustment, vC2 and up)
                [1CDh..1CFh]
                01 00 E8 --> licensed/metalgear/kain
                01 00 EE --> licensed/alone2
                06 00 E2 or 00 00 02 00 E8 --> licensed/wipeout
                02 00 DC --> unlicensed/elo
                02 00 D6 --> unlicensed/driver
                00 00 EE --> audio/lola
                00 00 FA --> audio/marilyn
                00 00 F4 --> audio/westen
                00 00 00 --> disk missing
               last byte is always in steps of 6
  1D0h 4     SCEx String
  1D4h 4     Zero
  1D8h 2     SCEx Counters (total,success)  ;for command 19h,05h
  1DAh 6       00h-filled     (or ... SS:FF)
  1E0h 6     Command Buffer (usually 19h,60h,E2h,01h = Read RAM Command)
  1E6h 7       00h-filled (unless destroyed by more-than-6-byte-commands)
  1EDh 3     Setloc setting (MM:SS:FF)
  1F0h 1       00h          (unless destroyed by more-than-6-byte-commands)
  1F1h 3       C0h 00h 00h ;or 20h,0Ch,50h or C0h,0Ch,08h ;for command(19h,75h)
                           ;or 00h,00h,00h for audio
                           ;or 80h,00h,00h for disk missing
  1F4h 4       00h-filled ... or SCEx string
  1F8h 1       00h
  1F9h 1     Selected Target (parameter from Play and SetSession commands)
  1FAh 5       00h-filled       ;01 01 00 8B 00 00   ;or 01 02 8B 00 00
                       01 00 8B 00 00 -- audio/unlicensed
                       01 01 00 00 00 -- licensed
  1FFh 1       00h-on power up, changes when disk inserted  ;or 01 = Playing
    1FDh 3       MM:SS:FF (only during command 19h,00h) (MM=98..99=TOC)
  200h 10    Subchannel Q (real values)
  20Ah 2       whatever
  20Ch 1     Zero
  20Dh 1     Desired Session (from SetSession command)
  20Eh 1     Current Session (actual location of drive head)
  20Fh 1     Zero
  210h 10    Subchannel Q (adjusted position values)
  21Ah 6     00h-filled
  220h 4     Data Sector Header (MM:SS:FF:Mode)
  224h 4     Data Sector CD-XA Subheader (file,channel,sm,ci)
  228h 1         00h
  229h 1     Usually 00h (shortly other value on power-up, and maybe on seek)
  22Ah 1         10h (or 00h when no disk)
  22Bh 3     00h-filled
  22Eh 2         01,03 or 0A,00 or 03,01 (or else for other disk)
  230h 3     00h-filled (or other during spin-up / read-toc or so)
  233h 0Dh   00h-filled (unused RAM)
```
Other/invalid addresses are:<br/>
```
  240h..2FFh  - Invalid (00h-filled) (no ROM, RAM, or I/O mapped here)
  300h..3FFh  - Mirror of 200h..2FFh    ;\the BIOS is doing that
  400h..FFFFh - Mirrors of 000h..3FFh   ;/mirroring by software
```

#### DTL-H2000 Memory Map
This version allows to read the whole 64Kbyte memory space (without mirroring
everything to first 300h bytes). I/O Ports and Variables are at different
locations:<br/>
```
  000h..0DFh   RAM Part 1 (C0h bytes)
  0E0h..0FFh   I/O Area
  100h..1DFh   RAM Part 2 (C0h bytes)
  1E0h..1FFh   I/O Area
  200h..2DFh   RAM Part 3 (100h bytes)
  2E0h..7FFFh  Unknown
  8000h-BFFFh  Unknown  (lower 16K of 32K EPROM) (or unused?)
  C000h-FFFFh  Firmware (upper 16K of 32K EPROM)
```

#### Writing to RAM
There is no command for writing to RAM, except that one can write to the
command/parameter buffer at 1E0h and up.<br/>
Normally, the longest known command should have 6 bytes (19h,76h,a,b,c,d), and
longer commands result in a "bad number of parameters" response. Despite that
error message, the controller still stores all parameter bytes in RAM, at
address 1E1h..2E0h, then wrapping back to 1E1h. Writing more than 16 bytes (FIFO
storage size) will mirror the FIFO content twice. Writing more than 32 bytes
(FIFO counter size) will work only when feeding extra data into the FIFO during
transmission.<br/>
Writing to 1E1h and up doesn't allow to do interesting things, such as
manipulating the stack and executing custom code on the CPU.<br/>

#### Subchannel Q Notes
The "adjusted position values" at 050h, 210h, 310h contain only position
information with ADR=1. The PSX ignores bit2 of the 4bit ADR value, so it also
treats ADR=5 as ADR=1. Additionally, during Lead-In, bytes 7..9 are overwritten
by the position value from bytes 3..5. The "real values" contain unadjusted
data, including ADR=2 and ADR=3 etc.<br/>



##   CDROM - Secret Unlock Commands
#### SecretUnlockPart1 - Command 50h --\> error(11h,40h)
#### SecretUnlockPart2 - Command 51h,"Licensed by" --\> error(11h,40h)
#### SecretUnlockPart3 - Command 52h,"Sony" --\> error(11h,40h)
#### SecretUnlockPart4 - Command 53h,"Computer" --\> error(11h,40h)
#### SecretUnlockPart5 - Command 54h,"Entertainment" --\> error(11h,40h)
#### SecretUnlockPart6 - Command 55h,&lt;region\> --\> error(11h,40h)
#### SecretUnlockPart7 - Command 56h --\> error(11h,40h)
```
  Caution: Supported only in BIOS version vC1 and up. Not supported in vC0.
  Caution: Supported only in Europe/USA. Nonfunctional in Japan/Asia.
  Caution: When unsupported, Parameter Fifo isn't cleared after the command.
```
Sending these commands with the correct strings (in order 50h through 56h) does
disable the "SCEx" protection. The region can be detected via test command
19h,22h, and must be translated to the following &lt;region\> string:<br/>
```
  "of America"    ;for NTSC/US          ;\
  "(Europe)"      ;for PAL/Europe       ; handled, and actually working
  "World wide"    ;for Yaroze           ;/
  "Inc."          ;for NTSC/JP          ;-non-functional
```
In the unlocked state, ReadN/ReadS are working for unlicensed CD-Rs, and for
imported CDROMs from other regions, both without needing modchips. However,
there are some cases which may still cause problems:<br/>

- The GetID command (1Ah) still identifies the disc as being unlicensed. The
same goes for the Get SCEx Counters test command (19h,05h).<br/>
- If a game sends the Reset command (1Ch), the BIOS would forget the unlocking.
The same goes for games that set the "HCRISD" I/O port bit.<br/>

Opening/closing the drive door does not affect the unlocking state.<br/>
The commands were discovered in September 2013, and appear to be supported
by all CDROM BIOS versions from vC1 up (including later PSones).<br/>
Note that the commands do always respond with error causes (even on successful
unlocking).<br/>
Japanese consoles contain code for processing the Secret Unlock commands, but
they are not actually executing that code. Even if they did execute it, they
would ignore the resulting unlocking flag. This makes the commands nonfunctional
in Japan/Asia regions.<br/>

#### SecretLock - Command 57h --\> error(11h,40h)
Undoes the unlocking and restores the normal locked state (same happens when
sending the Unlocking commands in wrong order or with wrong parameters).<br/>

#### SecretCrash - Command 58h..5Fh --\> Crash
Jumps to a data area and executes random code: the command table ends at 57h, and
the text "Licensed by" follows it. Results are more or less
unpredictable (as they involve executing undefined opcodes). Eventually the CPU
might hit a RET opcode and recover from the crash. BIOS version vC0 and the
Japanese versions return error(11h,40h) instead (taken from the firmware, not
tested).<br/>



##   CDROM - Video CD Commands
```
  Caution: Supported only on SCPH-5903, not supported on any other consoles.
  Caution: When unsupported, Parameter Fifo isn't cleared after the command.
```

```
  1Fh VideoCD      sub,a,b,c,d,e   acknowledge(stat,a,b,c,d,e)   ;<-- SCPH-5903 only
  1Fh..4Fh -       -               error(11h,40h)  ;-Unused/invalid
```

#### VideoCdSio - Cmd 1Fh,01h,JoyL,JoyH,State,Task,0 --\> acknowledge(stat,req,mm,ss,ff,x)
The JoyL/JoyH bytes contain 16bit button (and drive door) bits:<br/>
```
  0  Drive Door  (0=Open)    (from CDROM stat bit4) ;Open
  1  Button /\   (0=Pressed) (from PSX pad bit12) ;N/A       ;PBC: Back/LevelUp
  2  Button []   (0=Pressed) (from PSX pad bit15) ;Enter Menu
  3  Button ()   (0=Pressed) (from PSX pad bit13) ;Leave Menu     ;PBC: Confirm
  4  Button ><   (0=Pressed) (from PSX pad bit14) ;N/A
  5  Start       (0=Pressed) (from PSX pad bit3)  ;Play/Pause
  6  Select      (0=Pressed) (from PSX pad bit0)  ;Stop (prompt restart/resume)
  7  Always 0    (0)         (fixed)              ;N/A
  8  DPAD Up     (0=Pressed) (from PSX pad bit4)  ;Menu Up           ;PBC: +1
  9  DPAD Right  (0=Pressed) (from PSX pad bit5)  ;Menu Right/change ;PBC: +10
  10 DPAD Down   (0=Pressed) (from PSX pad bit6)  ;Menu Down         ;PBC: -1
  11 DPAD Left   (0=Pressed) (from PSX pad bit7)  ;Menu Left/change  ;PBC: -10
  12 Button R1   (0=Pressed) (from PSX pad bit11) ;Prev Track/Restart Track
  13 Button R2   (0=Pressed) (from PSX pad bit9)  ;Fast Forward (slowly)
  14 Button L1   (0=Pressed) (from PSX pad bit10) ;Next Track (if any)
  15 Button L2   (0=Pressed) (from PSX pad bit8)  ;Fast Backward (slowly)
```
The State byte can be:<br/>
```
  00h  Motor Off (or spin-up)   (when stat.bit1=0)
  01h  Playing                  (when stat.bit7=1)
  02h  Paused (and not seeking) (when stat.bit6=0)
  (note: State remains unchanged when seeking)
```
The Task byte can be:<br/>
```
  00h = Confirms that "Tocread" (aka setsession 1) request was processed
  01h = Detect VCD Disc (used on power-up, and after door open) (after spin-up)
  02h = Handshake (request ack response)
  0Ah = Door opened during play (error/door error)
  80h = No disc
  FFh = No change (nop)
```
The req byte in the acknowledge response can be:<br/>
```
  00h  Normal (no special event occurred and no action requested)
  01h  Request CD to Seek_and_play (using mm:ss:ff response parameter bytes)
  02h  Request CD to Pause                ;cmd(09h)    -->acknowledge(stat),complete(stat)
  03h  Request CD to Stop                 ;cmd(08h)    -->acknowledge(stat),complete(stat)
  04h  Request CD to Tocread (setsession1);cmd(12h,01h)-->acknowledge(stat),complete(stat)
  05h  Handshake Command was processed, and this is the "ack" response
  06h  Request CD to Fast Forward         ;cmd(04h)    -->acknowledge(stat)
  07h  Request CD to Fast Backward        ;cmd(05h)    -->acknowledge(stat)
  80h  Detect Command was processed, and disc was detected as VCD
  81h  Detect Command was processed, and disc was detected as Non-VCD
```

#### VideoCdSwitch - Cmd 1Fh,02h,flag,x,x,x,x --\> acknowledge(stat,0,0,x,x,x)
```
  00h      = Normal PSX Mode  (PortF.3=LOW)  (Audio/Video from GPU/SPU chips)
  01h..FFh = Special VCD Mode (PortF.3=HIGH) (Audio/Video from MDEC/OSD chips)
```

#### Some findings on the SC430924 firmware...
The version/date is "15 Aug 1996, version C2h", although the "C2h" is
misleading. The firmware is nearly identical to version "C1h" from PU-8 boards.
The parts added in normal "C2h" versions would be for PU-18 boards with
different cdrom chipset.<br/>

Compared to the original C1h version, there are only a few changes. One is an
initialization function for initializing port F on power-up. The other is a new
command (command 1Fh, inserted in the various command tables), with two
subfunctions (01h and 02h):<br/>

- Command 1Fh,01h,a,b,c,d,e --\> acknowledge(stat,a,b,c,d,e) Serial 5-byte
read-write<br/>
- Command 1Fh,02h,v,x,x,x,x --\> acknowledge(stat,0,0,x,x,x) Toggle 1bit (port
F.bit3)<br/>

In these commands:<br/>
```
  x = don't care/garbage
  v = toggle state (00h=normal=PortF.3=LOW, 01h..FFh=special=PortF.3=HIGH)
      (toggle gpu vs mpeg maybe?)
  a,b,c,d,e = five bytes sent serially, and five bytes response received
      serially (send/receive done simultaneously)
```

The Port F bits are:<br/>
```
  Port F.Bit0 = Serial Data In
  Port F.Bit1 = Serial Data Out
  Port F.Bit2 = Serial Clock Out
  Port F.Bit3 = Toggle (0=Normal, 1=Special)
```

Essentially, the only change is that the new command controls Port F. There is
no interaction with the remaining firmware: reading, seeking, and everything
else is working as usual, without any video-cd related changes.<br/>
The SCEx handling is also not affected. Video CDs would be seen as unlicensed
discs, so the PSX couldn't read anything from those discs, aside from Sub-Q
position data. The SCEx region is SCEI aka "Japan" (or actually for Asia in this
case).<br/>

#### Note
The SPU MUTE Flag (SPUCNT.14) does also affect VCD Audio (mute is applied to
the final analog audio amplifier). All other SPUCNT bits can be zero for VCD.<br/>



##   CDROM - Mainloop/Responses
#### SUB-CPU Mainloop
The SUB-CPU is running a mainloop that is handling hardware events (by simple
polling, not by IRQs). Each pass goes through these steps, in this order:<br/>
```
  drive mechanics
  receive SubQ from the DSP
  timed maintenance (seek, focus and door timeouts, etc.)
  read the decoder's status, then:
    take a new command and post its acknowledge (or error)
    deliver a received sector, posting data ready
  post a pending complete
  post a pending error
  post a pending end
```
Every step that posts a cause first reads back the cause bits that the CPU sees
in HINTSTS, and does nothing if they are not zero. A pass can therefore post at
most one cause, and nothing more is posted until the CPU has cleared it. Within
a pass, a new command comes before a received sector, which comes before the
pending complete, error and end causes.<br/>
There is no fixed priority across passes: an event that arrives after the
mainloop has gone past its step waits for the next pass, so a sector can be
delivered before a command that was written a moment earlier.<br/>
There is no fixed timing. If the mainloop is just checking for a specific event,
then a new event may be processed immediately. Otherwise it may take a whole
mainloop cycle until the SUB-CPU sees the event.<br/>
The mainloop cycle execution time isn't constant either. It may vary depending
on various details. In particular, some maintenance work is only handled
approximately 15 times per second, so there are 15 slow mainloop cycles
per second.<br/>

The order of steps that happen when sending a command to the CD controller looks roughly like this:
```
e.g. SetMode:
1. Command busy flag set immediately.
2. Response FIFO is populated.
3. Command is being processed.
4. Command busy flag is unset and parameter fifo is cleared.
5. Shortly after (around 1000-6000 cycles later), CDROM IRQ is fired.
```


#### Responses
The PSX can deliver one cause after another. Instead of using a real queue, the
HC05 keeps one flag per cause that has to be delivered later: complete, data
ready, error and end. There is no flag for the first response (acknowledge),
because that cause is posted as soon as the command has been executed.<br/>
The flag mechanism means that the SUB-CPU cannot hold more than one undelivered
data ready. The CDROM Decoder does notify the SUB-CPU about all newly received
sectors, and it can hold up to eight sectors in the 32K SRAM. However, the
SUB-CPU BIOS merely sets a sector-delivery-needed flag. It does not memorize
which/how many sectors need to be delivered. Accordingly, the PSX can use only
three of the available eight SRAM slots: one for currently pending data ready,
one for undelivered data ready, and one for currently/incompletely received
sector.<br/>

#### First Response (acknowledge) (or error if failed)
The first response is sent immediately after processing a command. In detail:<br/>
The mainloop checks for incoming commands once every few clock cycles, and
executes commands under the following condition:<br/>
```
  Main CPU has sent a command, AND, there is no INT pending
  (if an INT is pending, then the command won't be executed yet, but will be
  executed in following mainloop cycles; once when INT got acknowledged)
  (even if no INT is pending, the mainloop may generate data ready/complete before
  executing the command, if so, as said above, the command won't execute yet)
```
Once the command gets executed, the first response is sent immediately after the
command execution. The execution may only take a few clock cycles, or some more
cycles. For example, Init/ReadTOC include some time consuming initializations.
No other INTs are generated during command execution, so once the command
execution has started, it's guaranteed that the next INT will contain the first
response.<br/>

#### Second Responses (complete) (or error if failed)
Some commands do send a second response after actual command execution:<br/>
```
  07h MotorOn    E -               acknowledge(stat), complete(stat)
  08h Stop       E -               acknowledge(stat), complete(stat)
  09h Pause      E -               acknowledge(stat), complete(stat)
  0Ah Init         -               acknowledge(late-stat), complete(stat)
  12h SetSession E session         acknowledge(stat), complete(stat)
  15h SeekL      E -               acknowledge(stat), complete(stat)  ;\use prior Setloc
  16h SeekP      E -               acknowledge(stat), complete(stat)  ;/to set target
  1Ah GetID      E -               acknowledge(stat), complete/error(stat,flg,typ,atip,"SCEx")
  1Dh GetQ       E adr,point       acknowledge(stat), complete(10bytesSubQ,peak_lo)
  1Eh ReadTOC      -               acknowledge(late-stat), complete(stat)
```
In some cases (like seek or spin-up), it may take more than a second until the
2nd response is sent.<br/>
It is highly recommended to wait until the second response is generated before
sending a new command. The HC05 remembers only one command that still owes a
second response, and every new command replaces that entry, even Nop. So a new
command between first and second response cancels the complete cause of the
older command, although the operation itself (such as a seek) goes on, unless the
new command changes it. A complete cause that is already waiting for delivery is
still sent. GetID and GetQ don't use that entry, so their second response is not
cancelled this way. Errors that occur later are still sent, but an error that is
already waiting for delivery gets lost if the new command is executed first
(taken from the firmware, vC0 to vC3).<br/>
On a SCPH-9002, a Nop after the acknowledge did cancel the complete cause of Init,
MotorOn, Stop, Pause, SeekL, SeekP, SetSession and ReadTOC, and ReadN and ReadS
did cancel that of SeekP. GetID did still send its second response, which comes
right after the first one. A Nop sent during a SeekP beyond the end of the disc did
not cancel the error.<br/>
Error Notes: If the command has been rejected (error sent as 1st response) then
the 2nd response isn't sent. This happens eg. on wrong number of parameters, or
if disc missing. If the command fails at a later stage (error as 2nd response),
then there are cases where another error occurs as 3rd response (eg. on
SetSession=02h on non-multisession-disk, or on GetQ with an unknown point).<br/>

#### Data/Report Responses (data ready)
```
  03h Play       E (track)         acknowledge(stat), optional data ready(report bytes)
  04h Forward    E -               acknowledge(stat), optional data ready(report bytes)
  05h Backward   E -               acknowledge(stat), optional data ready(report bytes)
  06h ReadN      E -               acknowledge(stat), data ready(stat), datablock
  1Bh ReadS      E?-               acknowledge(stat), data ready(stat), datablock
```



##   CDROM - Response Timings
The hex tables below were measured on a PAL PSone and count CPU clock cycles
(33.8688 MHz, so 10000h cycles is about 1.94 ms). The command pickup tables are
in microseconds.<br/>
The HC05 main loop does extra work on some passes, so a command that arrives
during such a pass is answered later (the max values) than one that arrives
during a normal pass (the min values). How much later also depends on whether
the motor is on or off, and probably on other things like seeking.<br/>

#### First Response
The First Response interrupt is sent almost immediately after processing the
command (that is, when the mainloop sees a new command without any old
interrupt pending). For Nop, timings are as follows:<br/>
```
  Command            Average   Min       Max
  Nop (normal)       000c4e1h  0004a73h..003115bh
  Nop (when stopped) 0005cf4h  000483bh..00093f2h
```
In microseconds that is 1488 (563..5936) for Nop (normal) and 703 (546..1118)
for Nop (when stopped).<br/>

Timings for most other commands should be similar to the above. One exception is
the Init command, which is doing some initialization before sending the 1st
response:<br/>
```
  Init                   0013cceh  000f820h..00xxxxxh
```
The ReadTOC command is doing similar initialization, and should have similar
timing to the Init command. Some (rarely used) Test commands include things like
serial data transfers, which may be also quite slow.<br/>

#### Command Pickup
The first response arrives in two steps: the HC05 picks up the command and
clears BUSYSTS, then it posts the acknowledge (or error) cause. Both steps were
timed from the COMMAND write on SCPH-1000, SCPH-1001, two SCPH-5501, SCPH-7001
and SCPH-9002 consoles, polling HSTS and HINTSTS about every 1.9 us, 128
commands per case. Ranges are across consoles. Nop is command 01h, Test 20h is
command 19h with parameter 20h.<br/>
COMMAND write to BUSYSTS cleared, in us, motor off (lid open, no disc, or after Stop):<br/>
```
  Command      Min        Median     Max
  Nop          481..527   624..687   979..1199
  Test 20h     694..757   835..929   1186..1474
```
Older and newer boards behave the same here.<br/>
Motor on (disc spinning, SCPH-7001 and SCPH-9002), Nop has a median of
772..859, 90% of commands under 1700..2100, and a max of 3800..5600. Test 20h
peaks at 5000..6200.<br/>
BUSYSTS cleared to acknowledge cause, a constant per model that does not depend
on the motor, the number of parameters, or which of the two commands is used (for
Init, it takes about 0.6 to 2 ms):<br/>
```
  Model                  Min    Median
  SCPH-1000, SCPH-1001   62.6   62.8..64.0
  SCPH-5501, SCPH-7001   58.8   60.7..60.9
  SCPH-9002              57.9   60.2
```
A smaller group of responses comes about 15 us later (max 73.7..82.4). The
PSone Nop (when stopped) figures above fit the sum of the two steps.<br/>

#### Second Response
```
  Command                Average   Min       Max
  GetID                  0004a00h  0004922h..0004c2bh
  Pause (single speed)   021181ch  020eaefh..0216e3ch ;\time equal to
  Pause (double speed)   010bd93h  010477Ah..011B302h ;/about 5 sectors
  Pause (when paused)    0001df2h  0001d25h..0001f22h
  Stop (single speed)    0d38acah  0c3bc41h..0da554dh
  Stop (double speed)    18a6076h  184476bh..192b306h
  Stop (when stopped)    0001d7bh  0001ce8h..0001eefh
```
Moreover, Seek/Play/Read/SetSession/MotorOn/Init/ReadTOC are sending second
responses which depend on seek time (and spin-up time if the motor was off).
The seek timings are still unknown, and they are probably quite complicated:<br/>
The CDROM BIOS converts the seek distance to a number of tracks (spiral
windings), separately for minutes, seconds and sectors, so 1-minute seek distance
may have different timings than 59-second distance.<br/>
The amount of data per spiral winding increases towards ends of the disc. So
the drive head will need to be moved by a shorter distance when moving from
minute 59 to 60 than when moving from 00 to 01.<br/>
The CDROM BIOS contains a seek distance table with one entry for each of the
minutes 0 to 76. The values range from 486 tracks for minute 0 to 192 tracks for
minute 76. The BIOS adds them up minute by minute. However, it uses the table only
up to minute 70 (200 tracks). All minutes from 71 on count as only 60 tracks, so
seeks across that area should fall short and need more attempts
(taken from the firmware, vC0 to vC3, not tested).<br/>
80-minute CDRs may have tighter spiral windings, so the values of the table are
less accurate on them. That will probably raise the seek time, too.<br/>

#### Data Ready Rate
```
  Command                Average   Min       Max
  Read (single speed)    006e1cdh  00686dah..0072732h
  Read (double speed)    0036cd2h  00322dfh..003ab2bh
```
The data ready rate needs to be precise for CD-DA and CD-XA Audio streaming. The
exact clock cycle values should be SystemClock\*930h/4/44100Hz for Single Speed,
and half as much for Double Speed. The "Average" values in the table are
averages, not exact values.<br/>



##   CDROM - Response/Data Queueing
\[Below are some older/outdated test cases\]<br/>

#### Sector Buffer
The CDROM sector buffer is 32Kx8 SRAM (IC303). The buffer is apparently divided
into 8 slots, theoretically allowing to buffer up to 8 sectors.<br/>
BUG: The HC05 delivers only 2 of those 8 sectors (the oldest sector, and the
current/newest sector).<br/>
After processing the data ready for the oldest sector, one would expect the HC05
to post another data ready for the next newer sector. Instead, it jumps directly
to the newest sector and skips all other unprocessed sectors. There is no known
way to get around that effect.<br/>
The cause is in the HC05 firmware. The decoder writes every incoming sector into
the next slot of the buffer, round-robin. The HC05 remembers only one sector:
each time the decoder reports a new one, the HC05 reads that sector's buffer
address (CMADR) and overwrites the address it had before. When it posts data
ready, it points the CPU's read window at the address it holds at that moment.
So the CPU can reach only two sectors. One is the sector whose data ready is
already posted, because its window was set at that point. The decoder keeps
going round the slots, so the data of that sector can be overwritten while the
CPU waits, as in the test cases below. The other is the newest sector. The
sectors in between are never announced.<br/>
The rest of the 32Kbytes is not all wasted: the sound map XA-ADPCM blocks are
also stored in it (the decoder starts sound map transfers at 600Ch, 6A0Ch and
740Ch).<br/>
One should process data ready causes as soon as possible, ie. before the cdrom
controller receives and skips further sectors. Otherwise sectors would be lost
without notice. There appear to be absolutely no overrun status flags, nor
overrun error interrupts.<br/>

#### Sector Buffer Test Cases
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Process data ready --> receives sector header for 0:2:1
  Process data ready --> receives sector header for 0:2:2
  Process data ready --> receives sector header for 0:2:3
```
Above shows the normal flow when processing data ready causes as they arise. Now,
inserting delays (and not processing data ready causes during those delays):<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  delay(1)
  Process data ready --> receives sector header for 0:2:1 (oldest sector)
  Process data ready --> receives sector header for 0:2:6 (newest sector)
  Process data ready --> receives sector header for 0:2:7 (next sector)
```
Above suggests that the CDROM buffer can hold max 2 sectors (the oldest and
current one). However, using a longer delay:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  delay(2)
  Process data ready --> receives sector header for 0:2:9  (oldest/overwritten)
  Process data ready --> receives sector header for 0:2:11 (newest sector)
  Process data ready --> receives sector header for 0:2:12 (next sector)
```
Above indicates that sector buffer can hold 8 sectors (as the sector 1 slot is
overwritten by sector 9). And, another test with even longer delay:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  delay(3)
  Process data ready --> receives sector header for 0:2:17 (currently received)
  Process data ready --> receives sector header for 0:2:16 (newest full sector)
  Process data ready --> receives sector header for 0:2:17 (next sector)
  Process data ready --> receives sector header for 0:2:18 (next sector)
```
Above is a special case where sector 17 appears twice. The first one is the
sector 1 slot, which was overwritten by sector 9, and apparently then half
overwritten by sector 17.<br/>

#### Sector Buffer VS GetlocL Response Tests
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  GetlocL
  Process acknowledge --> receives getloc info for 0:2:0
  Process data ready --> receives sector header for 0:2:1
  Process data ready --> receives sector header for 0:2:2
  Process data ready --> receives sector header for 0:2:3
```
Another test, with Delay BEFORE Getloc:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  GetlocL
  Process data ready --> receives sector header for 0:2:1
  Process acknowledge --> receives getloc info for 0:2:6
  Process data ready --> receives sector header for 0:2:6
  Process data ready --> receives sector header for 0:2:7
```
Another test, with Delay AFTER Getloc:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  GetlocL
  Delay(1)
  Process acknowledge --> receives getloc info for 0:2:0
  Process data ready --> receives sector header for 0:2:5
  Process data ready --> receives sector header for 0:2:6
  Process data ready --> receives sector header for 0:2:7
```
Another test, with Delay BEFORE and AFTER Getloc:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  GetlocL
  Delay(1)
  Process data ready --> receives sector header for 0:2:9
  Process data ready --> receives sector header for 0:2:11
  Process acknowledge --> receives getloc info for 0:2:12
  Process data ready --> receives sector header for 0:2:12
  Process data ready --> receives sector header for 0:2:13
```

#### Sector Buffer VS Pause Response Tests
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Pause
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
Another test, with Delay BEFORE Pause:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  Pause
  Process data ready --> receives sector header for 0:2:1 (oldest)
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
Another test, with Delay AFTER Pause:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Pause
  Delay(1)
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
Another test, with Delay BEFORE and AFTER Pause:<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  Pause
  Delay(1)
  Process data ready --> receives sector header for 0:2:9 (oldest/overwritten)
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
In the test above, the CDROM is still writing to the internal buffer despite
Pause, and overwrites slot 1 by sector 9. This is because the HC05 does not take
the Pause command until the CPU has cleared the pending data ready.<br/>

#### Double Commands (Getloc then Pause)
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  GetlocL
  Pause
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  GetlocL
  Pause
  Process data ready --> receives sector header for 0:2:1
  Process data ready --> receives sector header for 0:2:6
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  GetlocL
  Delay(1)
  Pause
  Process acknowledge --> receives getloc info for 0:2:0 (first getloc response)
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  GetlocL
  Delay(1)
  Pause
  Process data ready --> receives sector header for 0:2:9 (oldest/overwritten)
  Process acknowledge --> receives stat=22h (first pause response)
  Process complete --> receives stat=02h (second pause response)
```

#### Double Commands (Pause then Getloc)
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Pause
  GetlocL
  Process acknowledge --> receives getloc info for 0:2:0 (first getloc response)
  Process data ready --> receives sector header for 0:2:1
  Process data ready --> receives sector header for 0:2:2
  Process data ready --> receives sector header for 0:2:3
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  Pause
  GetlocL
  Process data ready --> receives sector header for 0:2:1
  Process acknowledge --> receives getloc info for 0:2:6 (first getloc response)
  Process data ready --> receives sector header for 0:2:6
  Process data ready --> receives sector header for 0:2:7
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Pause
  Delay(1)
  GetlocL
  Process acknowledge --> receives stat=22h (first pause response)
  Process acknowledge --> receives getloc info for 0:2:6 (first getloc response)
  (No further INT's, ie. read is paused, but second-pause-response is lost).
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Pause
  Delay(1)
  GetlocL
  Delay(1)
  Process acknowledge --> receives stat=22h (first pause response)
  Process acknowledge --> receives getloc info for 0:2:6 (first getloc response)
  Process complete --> receives stat=02h (second pause response)
```
Another test,<br/>
```
  Setloc(0:2:0)+Read
  Process data ready --> receives sector header for 0:2:0
  Delay(1)
  Pause
  Delay(1)
  GetlocL
  Process data ready --> receives sector header for 0:2:9
  Process data ready --> receives sector header for 0:2:11
  Process acknowledge --> receives getloc info for 0:2:12 (first getloc response)
  Process data ready --> receives sector header for 0:2:12
  Process data ready --> receives sector header for 0:2:13
```
