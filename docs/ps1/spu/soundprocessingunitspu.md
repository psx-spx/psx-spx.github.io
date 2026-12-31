#   Sound Processing Unit (SPU)
The PlayStation's SPU is a direct evolution of the
[S-DSP](https://problemkaputt.de/fullsnes.htm#snesaudioprocessingunitapu) chip
Sony designed for the SNES. The main differences are:

- the SPU is no longer driven by a dedicated sound CPU but still has its own
  RAM bank for samples, upgraded from 64KB to 512KB;
- the number of voices and output sample rate were bumped to 24 and 44100Hz
  respectively;
- the BRR ADPCM format was extended from 9-byte blocks to 16-byte ones, with 5
  filters instead of 4;
- the S-DSP's "echo" functionality was replaced with a full stereo Schroeder
  reverberator;
- "external" audio inputs (from the CD-ROM drive and parallel port) are now
  digital and can be sent through reverb.

![SPU block diagram](diagrams/spu.svg)

[SPU Overview](#spu-overview)<br/>
[SPU ADPCM Samples](#spu-adpcm-samples)<br/>
[SPU ADPCM Pitch](#spu-adpcm-pitch)<br/>
[SPU Volume and ADSR Generator](#spu-volume-and-adsr-generator)<br/>
[SPU Voice Flags](#spu-voice-flags)<br/>
[SPU Noise Generator](#spu-noise-generator)<br/>
[SPU Control and Status Register](#spu-control-and-status-register)<br/>
[SPU Memory Access](#spu-memory-access)<br/>
[SPU Interrupt](#spu-interrupt)<br/>
[SPU Reverb Registers](#spu-reverb-registers)<br/>
[SPU Reverb Formula](#spu-reverb-formula)<br/>
[SPU Reverb Examples](#spu-reverb-examples)<br/>
[SPU Unknown Registers](#spu-unknown-registers)<br/>
[SPU Internal State Machine from SPU RAM Timing](#spu-internal-state-machine-from-spu-ram-timing)<br/>


##   SPU Overview
#### SPU I/O Port Summary
```
  1F801C00h..1F801D7Fh - Voice 0..23 Registers (eight 16bit regs per voice)
  1F801D80h..1F801D87h - SPU Control (volume)
  1F801D88h..1F801D9Fh - Voice 0..23 Flags (six 1bit flags per voice)
  1F801DA2h..1F801DBFh - SPU Control (memory, control, etc.)
  1F801DC0h..1F801DFFh - Reverb configuration area
  1F801E00h..1F801E5Fh - Voice 0..23 Internal Registers
  1F801E60h..1F801E7Fh - Unknown?
  1F801E80h..1F801FFFh - Unused?
```
Sony did not release register-level PS1 SPU documentation, but most register
names can be inferred from their SNES and/or PS2 counterparts. The PS2's SPU2 is
basically two PS1 SPU "cores" sharing the same memory, with minor changes. Some
aspects such as reverb were never documented at all, so the reverb configuration
registers listed here are given unofficial names instead.<br/>

#### SPU Memory layout (512Kbyte RAM)
```
  00000h-003FFh  CD Audio left  (1Kbyte) ;\CD Audio before Volume processing
  00400h-007FFh  CD Audio right (1Kbyte) ;/signed 16bit samples at 44.1kHz
  00800h-00BFFh  Voice 1 mono   (1Kbyte) ;\Voice 1 and 3 after ADSR processing
  00C00h-00FFFh  Voice 3 mono   (1Kbyte) ;/signed 16bit samples at 44.1kHz
  01000h-xxxxxh  ADPCM Samples  (first 16bytes usually contain a Sine wave)
  xxxxxh-7FFFFh  Reverb work area
```
As shown above, the first 4Kbytes are used as special capture buffers. If
desired, one can also use the Reverb hardware to capture output from other
voice(s).<br/>
The SPU memory is not mapped to the CPU bus. It can be accessed only via I/O,
or via DMA transfers (DMA4).<br/>

#### Voices
The SPU has 24 hardware voices. These voices can be used to reproduce sample
data, noise or can be used as a frequency modulator on the next voice. Each voice
has its own programmable ADSR envelope filter. The main volume can be
programmed independently for left and right output.<br/>

#### Voice Capabilities
All 24 voices have exactly the same capabilities (this is uncertain), except that
Voice 1 and 3 have a special Capture feature (see SPU Memory layout).<br/>
There seems to be no way to produce square waves without storing a square
waveform in memory, but this is uncertain. The DMA for that square wave data
wouldn't slow down the CPU bus, since SPU RAM isn't connected to the CPU
bus.<br/>

#### Additional Sound Inputs
External Audio can be input from the Expansion Port. The CDROM drive can be
commanded to play back normal Audio CDs (via Play command), or XA-ADPCM sectors
(via Read command), and to pass that data to the SPU.<br/>

#### Mono/Stereo Audio Output
The standard PSX Audio cables have separate Left/Right signals. That is good for
stereo TVs, but with a normal mono TV, only one of the two audio signals (Left
or Right) can be connected. PSX programs should thus offer an option to disable
stereo effects, and to output an equal volume to both cables.<br/>

#### Unstable and Delayed I/O
With the usual DEV4 Delay/Size setting (1F801014h=200931E1h), a 32bit write
to the SPU sometimes loses its low halfword, which keeps its old value. The
high halfword always lands. How often varies from none to about one
write in three; in a run of eight back-to-back 32bit writes, one of them loses
its low halfword. Splitting each 32bit write into two 16bit writes avoids it.
So does a longer Write Delay (1F801014h=200931EFh), or setting bit 9
(200933E1h). Clearing bit 8 (200930E1h) makes every 32bit write lose its high
halfword instead.<br/>
On the bus, two 16bit writes are two separate transactions, each asserting and
releasing both /CS and /WR. A 32bit write is one transaction: /CS stays
asserted for both halfwords, and only /WR is released and asserted again
between them. The gap between the two /WR pulses is the Recovery Period: with
200931E1h it is 5 cycles, the same as the gap between two transactions. With
bit 8 clear it drops to 1 cycle, which is when the SPU loses the second
halfword.<br/>
The SPU seems to process written values at 44100Hz rate, so it may take 1/44100
seconds (300h clock cycles) until it has actually applied the new value.<br/>

#### When a register write counts
In each 44.1kHz cycle the SPU takes the registers of one voice after the other, 24 CPU clock cycles apart:
those of Voice 0 right after the point where STATX is refreshed (within about 30 cycles), then Voice 1, and
so on up to Voice 23. So when the same register of Voice 1 and Voice 12 is written about 170 cycles after
that point, Voice 12 uses the new value one 44.1kHz cycle earlier than Voice 1. This is so for VxVOL,
VxPitch, ADSR and ENVX, and for the bits of EON and NON, which are taken one by one. The last 150 cycles
before STATX is refreshed again are the same for all voices.<br/>
The registers of one voice are not taken together. In CPU cycles after the refresh of STATX, for Voice V:
```
  24*V-27  start and repeat address (Voice 0 and 1: at 568 and 592 of the cycle before)
  24*V+13  ADSR, the voice's bit in EON, the bit of Voice V+1 in PMON
  24*V+21  VxPitch
  24*V+29  VxVOL
```
(Measured on the digital output of an SCPH-1001 with writes at places 4 cycles apart, so to about 5 cycles.)<br/>
Written at the same moment, a new VxVOL or ADSR, or a 0 in ATTR.Bit15, reaches the voice's output one sample later than a new ENVX
or a new bit in EON or NON. KON and KOFF are taken once for all voices, at the start of every second cycle.<br/>
ATTR.Bit15 (SPU enable) counts voice by voice: a voice whose place in the cycle comes while the bit is 0 ends
there, and one whose place does not come before the bit is 1 again plays on.<br/>
The main output follows after Voice 23, the right side about 700 CPU cycles after the refresh of STATX, the left
side about 740. MVOLR and MVOLL are taken there, and MVOLXR and MVOLXL step there or shortly after. ATTR.Bit14
(mute) is taken twice: about 600 cycles after the refresh for what the voices send to the reverb, and between 700
and 750 cycles after it for what they add to the output (the latter measured on an SCPH-1001 only).<br/>
The reverb unit runs after Voice 23, for the left side in one 44.1kHz cycle and for the right side in the next. It does
not take its registers all at once, but each one whenever it uses it, so a write in the middle counts for the rest of the
calculation. ESA counts for each single read or write of sound RAM, and ATTR.Bit7 for each write. These are the places
for the left side, in CPU cycles after the refresh of STATX, to about 4 cycles. The right side has the same ones for its
own registers.<br/>
```
  612  read [dLSAME]                 668  read [mLCOMB2]
  620  read [mLSAME-2]               676  read [mLCOMB3], take vCOMB1
  628  read [dRDIFF]                 688  read [mLCOMB4], take vCOMB2
  632  take vLIN, vWALL, vIIR        692  read [mLAPF1-dAPF1], take vCOMB3
  640  write [mLSAME]                700  read [mLAPF2-dAPF2]
  642  read [mLDIFF-2]               704  take vCOMB4, vAPF1, write [mLAPF1]
  648  take vLIN, vWALL again        708  take vAPF1 again, vAPF2
  656  read [mLCOMB1], take vIIR     724  write [mLAPF2]
       again, write [mLDIFF]         728  take vAPF2 again, for the output only
```
The buffer address goes on at the end of the 44.1kHz cycle with the right side, at about 760. (The order was measured on
SCPH-1001, SCPH-5501 and SCPH-7001, the places on the digital output of an SCPH-1001.)<br/>
EVOLR and EVOLL are taken at about 720 and 740 cycles (SCPH-1001 only), and reach the output one sample earlier than an
MVOL written at the same moment. For CD audio sent to the reverb, AVOLL and AVOLR are taken at about 550 and
580 cycles (SCPH-5501 and SCPH-7001 only).<br/>
The places of the voices are not the points where they read sound RAM (see Voice Interrupt): Voices 1 to 23 read shortly
after they have taken their registers, but Voice 0 only at the end of the cycle.
A new VxPitch does not change the read of Voice 1 to 23 that follows at once, only the one after it.
A start address written after a Key On, and a repeat address written shortly before the voice reads past the last
block, have to be there about 60 cycles before the voice's place for Voice 12, 15 and 23, and about 250 cycles
before it for Voice 0 and 1. A write after that is a 44.1kHz cycle late.<br/>
To find the point in a program, wait for STATX.Bit11 to change, and count the cycles from there with a timer.
Measured on SCPH-1001, SCPH-5501 and SCPH-7001 with up to six voices for each of these registers.<br/>
The bits of PMON are taken one by one too, the bit of a voice about 24 cycles before its VxPitch, that is, when
the SPU gets to the voice before it (setting the bits of Voice 1, 2, 12 and 15).<br/>
Reading goes by the same order: a step of the envelope or of a volume sweep shows in ENVX and VOLX when the SPU
gets to that voice, or shortly after (a rising envelope and a rising left volume, Voice 0, 1, 12 and 23). An
ENVX write at about that moment, within some 8 to 24 cycles, can get lost, and the envelope then goes on as if
nothing had been written. In the Voice 1 and 3 capture buffers, KON, KOFF, ENVX, ADSR and NON count from the same
points in the cycle as in the output.<br/>

#### SPU Bus-Width
The SPU is connected to a 16bit databus. 8bit/16bit/32bit reads and 16bit
writes are implemented. 32bit writes are also supported but can lose their low
halfword (see above). 8bit writes are not implemented:<br/>

- 8bit writes to odd addresses are simply ignored, without causing any
  exceptions.
- 8bit writes to even addresses are executed as 16bit writes. For example,
  `li v0, 12345678h; sb v0, spu_port` will write 5678h instead of 78h.

##   SPU ADPCM Samples
The SPU supports only "bit rate reduction" (BRR) ADPCM compressed samples.
Uncompressed samples seem to be totally unsupported, with one exception: one can
write uncompressed 16bit PCM samples to the Reverb Buffer. These can then be
output at 22050Hz, as long as they aren't overwritten by the hardware.<br/>

#### `0x1f801c06 + 0x10*N`: `SSA` (sample start address)
This register holds the sample start address (not the current address, ie. the
register doesn't increment during playback).<br/>
```
  15-0   Startaddress of sound in Sound buffer (in 8-byte units)
```
Writing to this register has no effect on the currently playing voice.<br/>
The start address is copied to the current address upon Key On (a few samples after
the KON write, see Key On latency).<br/>

#### `0x1f801c0e + 0x10*N`: `LSAX` (loop start address)
If the hardware finds an ADPCM header with Loop-Start-Bit, then it copies the
current address to the repeat address register.<br/>
If the hardware finds an ADPCM header with Loop-Stop-Bit, then it first reads
the rest of the ADPCM block, and after that copies the repeat address register
setting to the current address. Reading runs a few samples ahead of what is
heard, so this happens before the end of the block has been played (see When a
voice reads its data).<br/>
```
  15-0  Address sample loops to at end (in 8-byte units)
```
Normally, repeat works automatically via the above start/stop bits, and
software doesn't need to deal with the Repeat Address Register. However,
reading from it may be useful to sense if the hardware has reached a start bit.
Writing may also be useful in some cases, for example to redirect a one-shot
sample (with stop-bit, but without any start-bits) to a silent loop located
elsewhere in memory.<br/>
Writing to LSAX sets an internal per-voice flag that stops Loop-Start-Bits from
overwriting the register until the next Key On. This happens on any write, even
one that writes back the value already in the register, and also while the voice
is keyed off. Key On clears the flag, but does not change LSAX itself, so the
previous value remains until the voice reaches a block with the Loop-Start-Bit.<br/>
The exception is a write shortly after Key On. On each of the first three
samples after Key On is serviced, the voice fetches the header of the first
block (see Key On latency), and if that block has the Loop-Start-Bit, each fetch
copies its address to LSAX. A write made before the last of these three fetches
does not set the flag, so it is overwritten by the first block's Loop-Start-Bit,
or by the next Loop-Start-Bit found later in the sample. A write made after it
sets the flag as usual. The cutoff depends only on the time since Key On, not on
the pitch or on whether the first block has a Loop-Start-Bit.<br/>
A voice that is keyed on while it still reads another sample goes on reading that
one until the Key On is serviced. A Loop-Start-Bit found there still changes LSAX,
up to 3 samples after the KON write, and the new note starts with that address.
Writing LSAX prevents that, before the KON write or directly after it (SCPH-1001,
SCPH-5501, SCPH-7001).<br/>

#### Addresses in the middle of a block
Bit0 of SSA and LSAX is not ignored. Samples are made of 16-byte blocks, so with
Bit0 set the address points to the middle of one. The voice does not take the
second half for a block of its own: it plays the last 12 samples of the block
(those at 0Ah..0Fh), and goes on with the next block as usual. The data at
00h..09h is skipped.<br/>
The halfword at 08h is taken for the header only on the sample on which the voice
gets there. Its shift and filter apply to the first four of the 12 samples, its
Loop-Start-Bit copies the address of the block (with Bit0=0) to LSAX, and an IRQ
address of block+08h matches while one of block+00h does not. From the next
sample on it is the real header at 00h that counts. After Key On this
is so for the first two of the three header fetches.<br/>
A written LSAX reads back with Bit0 as it was written. Measured on SCPH-1001,
SCPH-5501 and SCPH-7001.<br/>

#### Sample Data (BRR/SPU-ADPCM)
Samples consist of one or more 16-byte blocks:<br/>
```
  00h       Shift (bit0-3) and Filter (bit4-7) (see Decoding below)
  01h       Flag Bits (see below)
  02h       Compressed Data (LSBs=1st Sample, MSBs=2nd Sample)
  03h       Compressed Data (LSBs=3rd Sample, MSBs=4th Sample)
  04h       Compressed Data (LSBs=5th Sample, MSBs=6th Sample)
  ...       ...
  0Fh       Compressed Data (LSBs=27th Sample, MSBs=28th Sample)
```

#### Decoding
```
  t = signed4bit(nibble) * 1000h
  if shift<=12 then s = t SAR shift
  if shift>=13 then s = -80h if the nibble is negative, else 0
  s = s + (((old*f0 SAR 5) + (older*f1 SAR 5)) SAR 1)
  s = MinMax(s,-8000h,+7FFFh)
  older=old, old=s
```
```
  Filter     0    1    2    3    4    5..15
  f0         0   +60  +115 +98  +122  0
  f1         0    0   -52  -55  -60   0
```
Each of the two products is rounded down with one more bit than the result
needs, and their sum is then rounded down again. Rounding each product to a whole
number, or rounding only the sum, gives results that drift away from the
hardware by tens of units over a few blocks.<br/>
The old/older values are not reset by Key On. The first block of a new sample
starts with values left by whatever the voice was decoding before, unless that
block uses filter 0 (or 5..15).<br/>
A voice decodes in groups of 12 samples, counted from its Key On, and the values
left are the last two samples of the latest group it has decoded. After a Key On
that was serviced while ATTR.Bit15=0, the voice's place in the groups isn't set
back, so the next note can start with the values of one group earlier or later.<br/>

#### Flag Bits (in 2nd byte of ADPCM Header)
```
  0   Loop End    (0=No change, 1=Set ENDX flag and Jump to [1F801C0Eh+N*10h])
  1   Loop Repeat (0=Force Release and set ADSR Level to Zero; only if Bit0=1)
  2   Loop Start  (0=No change, 1=Copy current address to [1F801C0Eh+N*10h])
  3-7 Unused     (usually 0, ignored by the hardware)
```
Possible combinations for Bit0-1 are shown below. Only Bit0-1 decide this. Bit2
and Bit3-7 make no difference, so a block flagged 07h latches its own address
and then repeats, looping on itself.<br/>
```
  Code 0 = Normal     (continue at next 16-byte block)
  Code 1 = End+Mute   (jump to Loop-address, set ENDX flag, Release, Env=0000h)
  Code 2 = Ignored    (same as Code 0)
  Code 3 = End+Repeat (jump to Loop-address, set ENDX flag)
```

#### Looped and One-shot Samples
The Loop Start/End flags in the ADPCM Header allow one or more sample block(s)
to be played in a loop. That can be either all block(s) endlessly repeated, or
only the last few block(s) of the sample.<br/>
There's no way to stop the output, so a one-shot sample must be followed by a
dummy block, with Loop Start/End flags both set, and all data nibbles set to
zero. That block gets endlessly repeated, but doesn't produce any sound.<br/>

#### When a voice reads its data
A voice reads a block in seven steps, one halfword (4 samples) at a time, and
stays one to two halfwords ahead of what it plays. At the start of each 44.1kHz
cycle, if 4 or fewer of the samples it has read are still waiting for the
interpolation, it reads the next halfword. The block header takes effect with
these reads:<br/>
```
  1st halfword (+02h)  Loop-Start-Bit: address copied to LSAX. IRQ9 for +00h
  4th halfword (+08h)  IRQ9 for +08h
  7th halfword (+0Eh)  Loop End: ENDX is set, and with Code 1 ENVX goes to 0
  next block           After a Loop End, its address is taken from LSAX
```
LSAX and ENVX change on the cycle of the read. The ENDX bit and the IRQ9 flag in
STATX follow within one cycle. The 24 ENVX registers change one after the other,
voice 0 first and 24 CPU clock cycles apart, while all ENDX bits change at once.
Voices keyed on together still play the same samples at the same time.<br/>
At a constant PITCH, halfword G of a note (counting from 0, 7 per block, G=2 and
up) is read when (j+1)\*PITCH/1000h reaches 4\*G-8, where j is the number of
cycles since the first step of the Attack phase. At PITCH=0100h, block 1 (G=7) is
read at j=319.<br/>
This matters when changing RAM or registers under a playing voice:<br/>

- New sample data must be written before its halfword is read. In a streaming
  buffer with the IRQ address at the start of one half, all of the other half has
  been read when the IRQ occurs, and can be refilled.
- A write to LSAX still redirects an end block until 4 samples of that block are
  left waiting. After that, it is too late for this Loop End.
- With Code 1 the envelope is cut before the last 8 samples of the block have
  been used, and samples 16 to 19 are only partly heard. Fill the last 12 samples
  of a one-shot with silence.

The header is not kept either. The SPU reads it again on every 44.1kHz cycle, so
a header changed while its block is being read takes effect:<br/>
```
  Shift/Filter     from the next halfword read
  Loop-Start-Bit   at once: address copied to LSAX, until the next block is read
  Loop End         looked at twice: for ENDX when the 7th halfword is read, and for
                   the jump when the next block is read
  Code 1           after the 7th halfword is read, on every cycle until the next
                   block is read: ENVX goes to 0
```
For example, a Loop End set between those two reads makes the voice jump without
setting ENDX. One that is cleared there sets ENDX, but the voice goes on with the
next block.<br/>

Measured on SCPH-1001, SCPH-5501 and SCPH-7001 with PITCH=0100h, 0200h, 0400h,
0800h, 1000h and 2000h. New sample data was tried at 0100h only, writes to LSAX at
0100h, 0400h and 1000h, header changes at 0100h.<br/>

#### SPU-ADPCM vs XA-ADPCM
The PSX supports two BRR formats: SPU-ADPCM (as described above), and XA-ADPCM.
XA-ADPCM is decompressed by the CDROM Controller, and sent directly to the sound
mixer, without needing to store the data in SPU RAM, nor needing to use a Voice
channel.<br/>
The compression method is the same for both formats, but the rounding given for
XA-ADPCM and its reserved shift values do not apply to SPU-ADPCM (see Decoding
above). Other differences are:<br/>

- The XA nibbles are arranged in a different order.
- XA uses 2x28 nibbles per block (instead of 2x14).
- XA blocks can contain mono or stereo data.
- XA supports only two sample rates.
- XA doesn't support looping.



##   SPU ADPCM Pitch
####  `0x1f801c04 + 0x10*N`: `PITCH`
```
  0-15  Sample rate (0=stop, 3FFFh=fastest, 4000h..FFFFh=same as 3FFFh)
```
Defines the ADPCM sample rate (1000h = 44100Hz). This register (and PMON)
affects only the ADPCM sample frequency, not the Noise frequency. The Noise
frequency is shared for all voices, and is defined in the ATTR register.<br/>

#### `0x1f801d90`: `PMON0` (voice 1..15 pitch modulation enable)
```
  0     Unused                 (no effect, voice 0 can't be modulated)
  1-15  Flags for Voice 1..15  (0=Normal, 1=Modulate by Voice 0..14)
```

#### `0x1f801d92`: `PMON1` (voice 16..23 pitch modulation enable)
```
  0-7   Flags for Voice 16..23  (0=Normal, 1=Modulate by Voice 15..22)
  8-15  Not used
```
Pitch modulation can generate "Frequency Sweep" effects by using the amplitude
from channel (x-1) as pitch factor for channel (x).<br/>
For example, output a very loud 1Hz sine-wave on channel 4, with ADSR volume
4000h, and with Left/Right volume=0 (unless you actually want to output it to
the speaker). Then additionally output a 2kHz sine wave on channel 5 with
PMON.Bit5 set. The "2kHz" sound should then repeatedly sweep within 1kHz..3kHz
range. For a more decent sweep in 1.8kHz..2.2kHz range, drop the ADSR volume of
channel 4.<br/>

#### Pitch Counter
The pitch counter is adjusted at 44100Hz rate as follows:<br/>
```
  Step = VxPitch                  ;range +0000h..+FFFFh (0...705.6 kHz)
  IF PMON.Bit(x)=1 AND (x>0)      ;pitch modulation enable
    Factor = VxOUTX(x-1)          ;range -8000h..+7FFFh (prev voice amplitude)
    Factor = Factor+8000h         ;range +0000h..+FFFFh (factor = 0.00 .. 1.99)
    Factor = Factor AND FFFEh     ;hardware ignores bit0 of the amplitude
    Step=SignExpand16to32(Step)   ;hardware glitch on VxPitch>7FFFh, make sign
    Step = (Step * Factor) SAR 15 ;range 0..1FFFFh (glitchy if VxPitch>7FFFh)
    Step=Step AND 0000FFFFh       ;hardware glitch on VxPitch>7FFFh, kill sign
  IF Step>3FFFh then Step=3FFFh   ;range +0000h..+3FFFh (0.. 176.4kHz)
  Counter = Counter + Step
```
Counter.Bit12 and up indicates the current sample (within an ADPCM block).<br/>
Counter.Bit4..11 are used as 8bit interpolation index.<br/>
VxPitch is read once per sample, when the SPU gets to that voice (see When a register write counts).<br/>

#### Maximum Sound Frequency
The Mixer and DAC support a 44.1kHz output rate, which allows tones of max
22.1kHz. The Reverb unit supports only half the frequency.<br/>
The pitch counter supports sample rates up to 176.4kHz. However, exceeding the
44.1kHz limit causes the hardware to skip samples. More precisely, it applies
incomplete interpolation on the 'skipped' samples.<br/>
VxPitch can theoretically be 0..FFFFh (max 705.6kHz), but normally 4000h..FFFFh
are simply clipped to max=3FFFh (176.4kHz). The exception is pitch modulation,
where the value is multiplied by 0.00..1.99 before clipping, so 4000h..FFFFh
could be used. In practice this works only for 4000h..7FFFh, as values
8000h..FFFFh are mistaken as signed values.<br/>

#### 4-Point Gaussian Interpolation
The table is called gaussian here and everywhere else, but it is not one. See
the fit below the table.<br/>
Interpolation is applied on the 4 most recent 16bit ADPCM samples
(new,old,older,oldest), using bit4-11 of the pitch counter as 8bit
interpolation index (i=00h..FFh):<br/>
```
  out =       ((gauss[0FFh-i] * oldest) SAR 14)
  out = out + ((gauss[1FFh-i] * older)  SAR 14)
  out = out + ((gauss[100h+i] * old)    SAR 14)
  out = out + ((gauss[000h+i] * new)    SAR 14)
  out = out SAR 1
```
The Gauss table contains the following values (in hex):<br/>
```
  -001h,-001h,-001h,-001h,-001h,-001h,-001h,-001h ;\
  -001h,-001h,-001h,-001h,-001h,-001h,-001h,-001h ;
  0000h,0000h,0000h,0000h,0000h,0000h,0000h,0001h ;
  0001h,0001h,0001h,0002h,0002h,0002h,0003h,0003h ;
  0003h,0004h,0004h,0005h,0005h,0006h,0007h,0007h ;
  0008h,0009h,0009h,000Ah,000Bh,000Ch,000Dh,000Eh ;
  000Fh,0010h,0011h,0012h,0013h,0015h,0016h,0018h ; entry
  0019h,001Bh,001Ch,001Eh,0020h,0021h,0023h,0025h ; 000h..07Fh
  0027h,0029h,002Ch,002Eh,0030h,0033h,0035h,0038h ;
  003Ah,003Dh,0040h,0043h,0046h,0049h,004Dh,0050h ;
  0054h,0057h,005Bh,005Fh,0063h,0067h,006Bh,006Fh ;
  0074h,0078h,007Dh,0082h,0087h,008Ch,0091h,0096h ;
  009Ch,00A1h,00A7h,00ADh,00B3h,00BAh,00C0h,00C7h ;
  00CDh,00D4h,00DBh,00E3h,00EAh,00F2h,00FAh,0101h ;
  010Ah,0112h,011Bh,0123h,012Ch,0135h,013Fh,0148h ;
  0152h,015Ch,0166h,0171h,017Bh,0186h,0191h,019Ch ;/
  01A8h,01B4h,01C0h,01CCh,01D9h,01E5h,01F2h,0200h ;\
  020Dh,021Bh,0229h,0237h,0246h,0255h,0264h,0273h ;
  0283h,0293h,02A3h,02B4h,02C4h,02D6h,02E7h,02F9h ;
  030Bh,031Dh,0330h,0343h,0356h,036Ah,037Eh,0392h ;
  03A7h,03BCh,03D1h,03E7h,03FCh,0413h,042Ah,0441h ;
  0458h,0470h,0488h,04A0h,04B9h,04D2h,04ECh,0506h ;
  0520h,053Bh,0556h,0572h,058Eh,05AAh,05C7h,05E4h ; entry
  0601h,061Fh,063Eh,065Ch,067Ch,069Bh,06BBh,06DCh ; 080h..0FFh
  06FDh,071Eh,0740h,0762h,0784h,07A7h,07CBh,07EFh ;
  0813h,0838h,085Dh,0883h,08A9h,08D0h,08F7h,091Eh ;
  0946h,096Fh,0998h,09C1h,09EBh,0A16h,0A40h,0A6Ch ;
  0A98h,0AC4h,0AF1h,0B1Eh,0B4Ch,0B7Ah,0BA9h,0BD8h ;
  0C07h,0C38h,0C68h,0C99h,0CCBh,0CFDh,0D30h,0D63h ;
  0D97h,0DCBh,0E00h,0E35h,0E6Bh,0EA1h,0ED7h,0F0Fh ;
  0F46h,0F7Fh,0FB7h,0FF1h,102Ah,1065h,109Fh,10DBh ;
  1116h,1153h,118Fh,11CDh,120Bh,1249h,1288h,12C7h ;/
  1307h,1347h,1388h,13C9h,140Bh,144Dh,1490h,14D4h ;\
  1517h,155Ch,15A0h,15E6h,162Ch,1672h,16B9h,1700h ;
  1747h,1790h,17D8h,1821h,186Bh,18B5h,1900h,194Bh ;
  1996h,19E2h,1A2Eh,1A7Bh,1AC8h,1B16h,1B64h,1BB3h ;
  1C02h,1C51h,1CA1h,1CF1h,1D42h,1D93h,1DE5h,1E37h ;
  1E89h,1EDCh,1F2Fh,1F82h,1FD6h,202Ah,207Fh,20D4h ;
  2129h,217Fh,21D5h,222Ch,2282h,22DAh,2331h,2389h ; entry
  23E1h,2439h,2492h,24EBh,2545h,259Eh,25F8h,2653h ; 100h..17Fh
  26ADh,2708h,2763h,27BEh,281Ah,2876h,28D2h,292Eh ;
  298Bh,29E7h,2A44h,2AA1h,2AFFh,2B5Ch,2BBAh,2C18h ;
  2C76h,2CD4h,2D33h,2D91h,2DF0h,2E4Fh,2EAEh,2F0Dh ;
  2F6Ch,2FCCh,302Bh,308Bh,30EAh,314Ah,31AAh,3209h ;
  3269h,32C9h,3329h,3389h,33E9h,3449h,34A9h,3509h ;
  3569h,35C9h,3629h,3689h,36E8h,3748h,37A8h,3807h ;
  3867h,38C6h,3926h,3985h,39E4h,3A43h,3AA2h,3B00h ;
  3B5Fh,3BBDh,3C1Bh,3C79h,3CD7h,3D35h,3D92h,3DEFh ;/
  3E4Ch,3EA9h,3F05h,3F62h,3FBDh,4019h,4074h,40D0h ;\
  412Ah,4185h,41DFh,4239h,4292h,42EBh,4344h,439Ch ;
  43F4h,444Ch,44A3h,44FAh,4550h,45A6h,45FCh,4651h ;
  46A6h,46FAh,474Eh,47A1h,47F4h,4846h,4898h,48E9h ;
  493Ah,498Ah,49D9h,4A29h,4A77h,4AC5h,4B13h,4B5Fh ;
  4BACh,4BF7h,4C42h,4C8Dh,4CD7h,4D20h,4D68h,4DB0h ;
  4DF7h,4E3Eh,4E84h,4EC9h,4F0Eh,4F52h,4F95h,4FD7h ; entry
  5019h,505Ah,509Ah,50DAh,5118h,5156h,5194h,51D0h ; 180h..1FFh
  520Ch,5247h,5281h,52BAh,52F3h,532Ah,5361h,5397h ;
  53CCh,5401h,5434h,5467h,5499h,54CAh,54FAh,5529h ;
  5558h,5585h,55B2h,55DEh,5609h,5632h,565Bh,5684h ;
  56ABh,56D1h,56F6h,571Bh,573Eh,5761h,5782h,57A3h ;
  57C3h,57E2h,57FFh,581Ch,5838h,5853h,586Dh,5886h ;
  589Eh,58B5h,58CBh,58E0h,58F4h,5907h,5919h,592Ah ;
  593Ah,5949h,5958h,5965h,5971h,597Ch,5986h,598Fh ;
  5997h,599Eh,59A4h,59A9h,59ADh,59B0h,59B2h,59B3h ;/
```
The PSX table is a bit different from the SNES table: Values up to 3569h are
smaller than on SNES, the remaining values are bigger than on SNES, and the width
of the PSX table entries is 4bit higher than on SNES.<br/>
The PSX table is normalized to 255/256 rather than to unity: each four values
(gauss[000h+i], gauss[0FFh-i], gauss[100h+i], gauss[1FFh-i]) sum up to 7F80h,
which is exactly 8000h\*255/256. Per-entry rounding spreads the actual sums over
7F7Fh..7F81h. That 1/256 shortfall is headroom rather than an error: it
guarantees the interpolation cannot exceed the 8000h limit. Exceeding it is the
hardware glitch the SNES suffers from.<br/>
The table is a four-term cosine window of the Nuttall family, not a gaussian
despite the name. It carries a small negative lobe (the first sixteen entries
are -1) that no gaussian reproduces. Writing x = (511.5-n)/256, a least-squares
fit of c0+c1\*cos(pi\*x/2)+c2\*cos(pi\*x)+c3\*cos(3\*pi\*x/2) tracks the table to a
maximum error of 6 on a 59B3h peak.<br/>
The four taps sit a quarter period apart, so every non-DC harmonic cancels
between them and the sum above collapses to 4\*c0. The fitted c0 is 8160.0039,
giving 4\*c0 = 32640.0155 against 7F80h = 32640. The normalization is the
window's DC term. No cosine series in that basis with fewer than fifteen
coefficients reproduces all 512 entries exactly, so the table is best kept
literal.<br/>

#### Waveform Examples
```
  Incoming ADPCM Data ---> Interpolated Data
   _   _   _   _
  | | | | | | | |           .   .   .   .    Nibbles=79797979, Filter=0
  | | | | | | | |     ---> / \ / \ / \ / \   HALF-volume ZIGZAG-wave
  | |_| |_| |_| |_            '   '   '   '
   ___     ___
  |   |   |   |              .'.     .'.     Nibbles=77997799, Filter=0
  |   |   |   |       --->  /   \   /   \    FULL-volume SINE-wave
  |   |___|   |___         '     '.'     '.
   _______                     ___
  |       |                  .'   '.         Nibbles=77779999, Filter=0
  |       |           --->  /       \        SQUARE wave (with rounded edges)
  |       |_______         '         '.____
   _____         _             __
  |     |_     _|            .'  ''.    .'   Nibbles=7777CC44, Filter=0
  |       |___|       --->  /       '..'     CUSTOM wave-form
  |                        '
```



##   SPU Volume and ADSR Generator
#### `0x1f801c08 + 0x10*N`: `ADSR1`
```
  15    Attack Mode       (0=Linear, 1=Exponential)
  -     Attack Direction  (Fixed, always Increase) (until Level 7FFFh)
  14-10 Attack Shift      (0..1Fh = Fast..Slow)
  9-8   Attack Step       (0..3 = "+7,+6,+5,+4")
  -     Decay Mode        (Fixed, always Exponential)
  -     Decay Direction   (Fixed, always Decrease) (until Sustain Level)
  7-4   Decay Shift       (0..0Fh = Fast..Slow)
  -     Decay Step        (Fixed, always "-8")
  3-0   Sustain Level     (0..0Fh)  ;Level=(N+1)*800h
```

#### `0x1f801c0a + 0x10*N`: `ADSR2`
```
  31    Sustain Mode      (0=Linear, 1=Exponential)
  30    Sustain Direction (0=Increase, 1=Decrease) (until Key OFF flag)
  29    Not used?         (should be zero)
  28-24 Sustain Shift     (0..1Fh = Fast..Slow)
  23-22 Sustain Step      (0..3 = "+7,+6,+5,+4" or "-8,-7,-6,-5") (inc/dec)
  21    Release Mode      (0=Linear, 1=Exponential)
  -     Release Direction (Fixed, always Decrease) (until Level 0000h)
  20-16 Release Shift     (0..1Fh = Fast..Slow)
  -     Release Step      (Fixed, always "-8")
```
The Attack phase starts when the software sets the voice ON flag (see below).
The hardware then automatically goes through Attack/Decay/Sustain, and switches
from Sustain to Release when the software sets the Key OFF flag.<br/>

#### `0x1f801d80`: `MVOLL` (main volume left)
#### `0x1f801d82`: `MVOLR` (main volume right)
#### `0x1f801c00 + 0x10*N`: `VOLL` (voice volume left)
#### `0x1f801c02 + 0x10*N`: `VOLR` (voice volume right)
Direct Volume Mode (when Bit15=0):<br/>
```
  15    Must be zero      (0=Direct Mode)
  0-14  Voice volume/2    (-4000h..+3FFFh = Volume -8000h..+7FFEh)
```
Sweep Volume Mode (when Bit15=1):<br/>
```
  15    Must be set       (1=Sweep Mode)
  14    Sweep Mode        (0=Linear, 1=Exponential)
  13    Sweep Direction   (0=Increase, 1=Decrease)
  12    Sweep Phase       (0=Positive, 1=Negative)
  7-11  Not used?         (should be zero)
  6-2   Sweep Shift       (0..1Fh = Fast..Slow)
  1-0   Sweep Step        (0..3 = "+7,+6,+5,+4" or "-8,-7,-6,-5") (inc/dec)
```
Sweep is another Volume envelope, in addition to the ADSR volume envelope.
Unlike ADSR, sweep can be used for stereo effects, such as blending from left to
right.<br/>
Sweep starts at the current volume, which can be set via Bit15=0. Caution: the
Bit15=0 setting isn't applied until the next 44.1kHz cycle. So setting the
initial level with Bit15=0, followed by the sweep parameter with Bit15=1, works
only if there's a suitable delay between the two operations. Otherwise the fixed
level is lost, and the sweep starts from the volume before it (measured on
SCPH-5501 and SCPH-7001). A delay of clearly more than one 44.1kHz cycle is always enough. Until the SPU has taken a fixed level, VOLX and MVOLX
return the old one too. Once sweep is
started, the current volume level increases to +7FFFh, or decreases to
0000h.<br/>
The current level can be read back from VOLXL/VOLXR (1F801E00h+N\*4). Sweep
steps at the same rate as an ADSR envelope with the same Shift value: with
Shift=12 the step is applied every other sample, with Shift=16 every 32nd
sample (tested for shift values 12, 13 and 16). Step sizes, the end of a
decrease and the Exponential Increase slowdown from 6000h are as in the envelope
pseudo code below. SCPH-1001, SCPH-5501 and SCPH-7001 go through the same levels
as the pseudo code in all eight modes. That was tested for the first 13 steps, with
Shift=0..16, every Step and six start levels, spread over the volumes of Voice 1 and
22 and the main volume.<br/>
Negative Phase with Increase moves the volume towards -8000h using the
decrease step sizes (-8..-5), from either a positive or a negative start
(a positive volume goes down through zero), and saturates at -8000h.
Negative Phase with Decrease, from a negative volume, moves towards zero and
stops at 0000h, in linear mode after up to one step past it.<br/>
In Exponential Decrease mode from a negative volume the Phase bit decides. With
Phase=0 the volume goes to 0000h with the next sample, at any Shift and Step. With
Phase=1 it moves towards zero and stops at a level set by bits 0-6:<br/>
```
  Bits 0-6   00h   10h   20h   28h   2Ch   2Dh   2Eh   2Fh   30h   34h
  Stops at   FFFFh FFE1h FE01h F801h F001h EDB7h EAABh E667h F001h F001h
```
A positive volume decreases to 0000h with either Phase. Voice and main volume
sweeps behave alike.<br/>

#### `0x1f801db0`: `AVOLL` (I2SA/CD-ROM volume left)
#### `0x1f801db2`: `AVOLR` (I2SA/CD-ROM volume right)
#### `0x1f801db4`: `BVOLL` (I2SB/PIO volume left)
#### `0x1f801db6`: `BVOLR` (I2SB/PIO volume right)
```
  0-15  Volume  (-8000h..+7FFFh)
```
Note: The CD-ROM controller supports additional CD volume control (including
the ability to convert stereo CD output to mono, or to swap left/right channels).<br/>

#### Envelope Operation depending on Shift/Step/Mode/Direction
```
  ; Precalculation, depends on AdsrLevel in the exponential modes.
  ; StepValue is 0 for Decay and Release.
  AdsrStep = 7 - StepValue
  IF (Decreasing AND exponential) OR (Decreasing XOR PhaseNegative) THEN
    AdsrStep = NOT AdsrStep ; +7,+6,+5,+4 => -8,-7,-6,-5
  AdsrStep = AdsrStep SHL Max(0,11-ShiftValue)
  CounterIncrement = 8000h SHR Max(0,ShiftValue-11) 
  IF exponential AND increase AND (AdsrLevel>=6000h OR AdsrLevel<-6000h) THEN
    IF ShiftValue >= 30 THEN
      CounterIncrement = 8000h SHR (ShiftValue-25)  ;hardware glitch, see below
    ELSE IF ShiftValue < 10 THEN
      AdsrStep /= 4 ; SHR 2
    ELSE IF ShiftValue >= 11 THEN
      CounterIncrement /= 4 ; SHR 2
    ELSE
      AdsrStep /= 2 ; SHR 1
      CounterIncrement /= 2 ; SHR 1
  ELSE IF exponential AND decrease THEN
    AdsrStep = (AdsrStep*AdsrLevel) SAR 15  ;rounds down

  IF all Shift and Step bits are 1 THEN     ;7Fh, or 1Fh for Release (it has no Step bits)
    CounterIncrement = 0
  ELSE
    CounterIncrement = MAX(CounterIncrement, 1)

  ; Runs once per 44.1kHz clock.
  Counter = (Counter AND 7FFFh) + CounterIncrement

  ; A decrease that is at zero or past it ends here, at any rate, 7Fh and 1Fh included.
  IF decreasing THEN
    IF (PhaseNegative=0 AND AdsrLevel<=0) OR
       (PhaseNegative=1 AND linear AND AdsrLevel>=0) THEN
      AdsrLevel = 0
      RETURN

  IF (Counter AND 8000h) = 0 THEN
    RETURN ; No step this cycle.

  AdsrLevel = CLAMP(AdsrLevel + AdsrStep, -8000h..+7FFFh)
```

So the last step of a linear decrease can go past zero. The level is then on the
other side for exactly one sample, with the sample inverted, before it is 0. For
example, a linear Release with Shift=0 from 2222h reads 2222h, E222h, 0000h in
ENVX. This was tested for Sustain, Release and volume sweeps.

The changes between the phases are also looked at on every sample, before the
step (ENVX written during Attack and Decay, on SCPH-1001, SCPH-5501 and SCPH-7001):
```
  IF Attack AND AdsrLevel=7FFFh THEN go to Decay
  IF Decay AND ((AdsrLevel SHR 11) AND 0Fh)<=N AND AdsrLevel<>7FFFh THEN go to Sustain
```
N is the Sustain Level field. With N=0Fh a Decay from 7FFFh therefore holds that
level until its first step, and then goes to Sustain. The compare leaves the sign
out: during Decay with N=5, a written level of AFFFh goes to Sustain at once, and an
increasing Sustain goes on from there, while B000h goes to 0.

The steps of all voices come from one free-running counter that Key On does not
reset. Two voices with the same rate step on the same samples, whenever each was
keyed on, and the first step of a slow envelope can come at any time within its
period. The Counter of the pseudo code above stands for this shared one: with a
sample count n that all voices share and P = 8000h / CounterIncrement, a step comes
when n modulo P is P/2, also right after the rate has changed. So the steps of
different periods never fall on the same sample, unless one of them is 1. Volume
sweeps use the same counter: a voice volume sweep, a main volume sweep and an
envelope with the same rate step in the same 44.1kHz cycle, whenever each was
started (less than one cycle apart when tested with Shift=11h, Step=0, linear
increase, and the envelope in Attack, on SCPH-1000, SCPH-1001, SCPH-5501 and
SCPH-7001).

Exponential Increase is not really exponential. It simply changes to a slower
linear increase rate at higher volume levels, positive or negative.

Phase invert causes the step to be positive in decreasing mode, otherwise
negative.

Using a step value of all-ones causes the volume to never step, i.e. 0x7f, or 0x1f
for release. A decrease from the wrong side of zero still goes to 0 with the next
sample, except in exponential mode with inverted phase.

Rates that step at all do so at least every 8000h samples (0.74 seconds): shift
values 26 to 31 all have that period, and differ only in the step value. The
exception is Exponential Increase in its slower part, from 6000h on, with a shift
value of 30 or 31, which steps every 32 samples (30) or every 64 samples (31), with the normal
step of +7,+6,+5,+4. Measured on SCPH-5501 and SCPH-7001 for ADSR and for voice
volume sweeps with positive phase, and the exception on SCPH-1000 as well. With a
sweep below -6000h the exception was measured on SCPH-1001, SCPH-5501 and SCPH-7001.

Phase invert behaves as follows. In increasing mode a positive volume decreases
through zero, then goes on to the maximum negative (inverted) volume, and saturates
only there. In decreasing mode a positive volume goes to zero with the next sample if
linear, and decays to zero if exponential.

Phase inversion is commonly used in "Dolby Surround" for simulating sound
effects that should play through the rear speakers. There are also some cases
where it is incorrectly used, such as Wipeout 3, where it sets a positive
volume with an inverted sweep, but since all the rate bits are set to 1, the
volume never steps, and it stays positive. If the rate had any bits clear,
then the volume would slowly decrease to zero, then up to -8000h, growing
louder but with phase inversion.

#### `0x1f801c0c + 0x10*N`: `ENVX` (voice envelope volume)
```
  15-0  Current ADSR Volume  (-8000h..+7FFFh)
```
Negative levels come from a manual write, or from a linear decrease, which can go
below 0 for one sample by up to one step (see the pseudo code above).<br/>
The register is read/writeable. A write lets the ADSR generator "jump" to the
written level: the next steps go on from there, in the phase the voice is in.
Attack, Decay, Sustain and Release all do so. A rate that never steps holds the
written level, except for a negative one in a decrease, and for 7FFFh in Attack,
which goes on to Decay. After Key Off, a voice whose level has reached 0 is still in its
Release phase, so a write makes it audible again, until Release brings it back
to 0. A voice ended by an End flag without Repeat, or by ATTR.Bit15=0, stays
silent: ENVX goes back to 0, until the next Key On. Negative levels invert the
sample, and a decreasing Sustain or a Release sets them to 0 with the next sample.<br/>
Two kinds of write are lost. One is a level written between a KON write and the
start of the Attack phase (see Key On latency), however often it is written. The
other is a write that falls into a window of less than 16 CPU cycles, which comes
once per sample. The windows of Voice 1, 12 and 23 come 264 cycles after each
other, that is 24 cycles per voice, so this looks like the SPU updating the levels
of its voices in turn. Software that depends on a level can write it a second time
about 400 cycles later.<br/>
Measured on SCPH-1001, SCPH-5501 and SCPH-7001 (negative levels in Release on
SCPH-1000, SCPH-5501 and SCPH-7001).<br/>
This register is most commonly used to check if a given channel has finished
playback of a sample and is idle.<br/>

#### `0x1f801db8`: `MVOLXL` (current main volume left)
#### `0x1f801dba`: `MVOLXR` (current main volume right)
#### `0x1f801e00 + 0x4*N`: `VOLXL` (current voice volume left)
#### `0x1f801e02 + 0x4*N`: `VOLXR` (current voice volume right)
```
  0-15  Current Volume  (-8000h..+7FFFh)
```
These are internal registers, normally not used by software (the Volume
settings are usually set via Ports 1F801D80h and 1F801C00h+N\*10h). Each voice is
multiplied by ENVX, and then by VOLXL and VOLXR, see SPU Mixer below.<br/>

#### Note
Negative volumes are phase inverted, otherwise same as positive.<br/>

#### SPU Mixer
All voices, CD audio, and the reverb output are one sum, which is saturated once, and main
volume is applied after that. So, voices that are too loud together stay
distorted when the main volume is lowered. VOLXL and MVOLXL are twice the value of
the volume registers, EVOLL and AVOLL are the registers as they are.<br/>
```
  Voice = Sample*ENVX SAR 15
  Sum   = SUM(Voice(0..23)*VOLXL(0..23) SAR 14)
        + (CD*AVOLL SAR 14) + (Wet*EVOLL SAR 14)
  Out   = MinMax(Sum SAR 1, -8000h, +7FFFh)
  Left  = Out*MVOLXL SAR 15          ;to the DAC (+8000h becomes +7FFFh)
  Mix   = (SUM(Voice(x)*VOLXL(x) SAR 14) + (CD*AVOLL SAR 14)) SAR 1  ;to reverb
```
The sum has enough bits for all 24 voices at full volume, and the order of the
voices doesn't matter. "Mix" contains only voices that have their EON bit set,
and CD audio only if SPUCNT.bit2 is set. It is saturated separately. Main volume
affects the reverb output, but not the reverb input.<br/>
This was measured on the digital output of a SCPH-1001. "Mix" was also measured
on SCPH-1000, SCPH-5501 and SCPH-7001, with CD audio on the last two. CD audio
in the dry sum is assumed to work the same way as in "Mix".<br/>



##   SPU Voice Flags
#### `0x1f801d88`: `KON0` (voice 0..15 key on, write-only)
```
  0-15  Voice 0..15 On  (0=No change, 1=Start Attack/Decay/Sustain)
```

#### `0x1f801d8a`: `KON1` (voice 16..23 key on, write-only)
```
  0-7   Voice 16..23 On  (0=No change, 1=Start Attack/Decay/Sustain)
  8-15  Not used
```
Starts the ADSR Envelope, and automatically initializes ADSR Volume to zero.<br/>

#### Key On latency
KON writes are not acted on immediately. The SPU looks at KON and KOFF once every
2 samples (1536 CPU cycles), so a write can wait up to 2 samples before it is
picked up. For a write made right
at a STATX.Bit11 edge, ENVX becomes nonzero 6 or 7 samples later.<br/>
The phase of that grid relative to the capture buffer write position (see
STATX.Bit11) is fixed for a given power-on, but differs from one power-on to the
next. Code that times a Key On from a Bit11 edge therefore sees the sound start
at capture buffer index 8 on some boots and index 9 on others (same console,
same code), and an ADSR curve sampled on Bit11 edges sits up to two samples of
envelope progress apart between such boots. Tests comparing capture buffer
contents against a reference should allow for a one-sample offset.<br/>
Once Key On is serviced, the voice stays silent for four samples. On each of the
first three, it fetches the header of the first block and applies its
Loop-Start-Bit; ENDX is cleared on the first of them. The Attack phase starts
on the fifth sample, so ENVX becomes nonzero four samples after ENDX is
cleared.<br/>
SSA is not taken at the KON write either, but between 1.5 and 2 samples after the
SPU has looked at KON. A write to SSA before that still changes the note. From 4
samples after the KON write on, SSA can be set up for the next note. Measured on
SCPH-1001, SCPH-5501 and SCPH-7001 with Voice 1.<br/>
Playback starts two samples before the Attack phase: the interpolation is loaded
with the first four ADPCM samples, and the pitch counter then advances twice
while the voice is still silent. At PITCH=1000h, the first audible sample is
interpolated from ADPCM samples 2 to 5 (counting from 0).<br/>

#### `0x1f801d8c`: `KOF0` (voice 0..15 key off, write-only)
```
  0-15  Voice 0..15 Off (0=No change, 1=Start Release)
```

#### `0x1f801d8e`: `KOF1` (voice 16..23 key off, write-only)
```
  0-7   Voice 16..23 Off (0=No change, 1=Start Release)
  8-15  Not used
```
For a full ADSR pattern, OFF would usually be issued in the Sustain period.
However, it can be issued at any time, for example to abort Attack, skip the
Decay and Sustain periods, and switch immediately to Release.<br/>
A keyed-off voice keeps advancing through the sample data and applying
Loop-Start-Bits to LSAX, whether or not the SPU IRQ is enabled.<br/>

#### KON and KOFF writes close together
The SPU looks at the four registers KON0, KON1, KOF0 and KOF1 once every 2
samples. It takes their current values, and does not act on a register again
until that register is written again. So if a register is written twice between
two looks, only the second write counts:<br/>
```
  KON0=0002h, then KON0=0004h     ;only Voice 2 starts, Voice 1 doesn't
  KON0=0002h, then KON0=0000h     ;nothing starts
  KOF0=0002h, then KOF0=0000h     ;nothing is released
  KON0=0002h, then KON1=0001h     ;Voice 1 and Voice 16 both start
```
To start several voices, collect their bits and write each register once, or
leave at least 1536 cycles between two writes to the same register.<br/>
At the first look after its Key On, a voice ignores its KON and KOFF bits. They
are dropped, not delayed: a Key Off written right after the Key On is lost, and
the note keeps playing. A Key Off less than 2 samples after the KON write is
always lost, and one 4 or more samples after it always works. In between, it
depends on where the writes fall on the 2-sample grid. So leave at least 3072
cycles between Key On and Key Off of the same voice.<br/>
If a voice has both bits set at the same look, it is keyed on, whichever was
written first. A Key Off followed right away by a Key On restarts the voice.<br/>
Release starts on the same 2-sample grid. A Key Off that comes before the Attack
phase has started leaves the voice silent.<br/>
Measured on SCPH-1000, SCPH-5501 and SCPH-7001 with Voice 1, 2, 16 and 17.<br/>

#### `0x1f801d9c`: `ENDX0` (voice 0..15 end reached)
```
  0-15  Voice 0..15 Status (0=Newly Keyed On, 1=Reached LOOP-END)
```

#### `0x1f801d9e`: `ENDX1` (voice 16..23 end reached)
```
  0-7   Voice 16..23 Status (0=Newly Keyed On, 1=Reached LOOP-END)
  8-15  Not used
```
The bits get CLEARED when the voice is keyed on, on the first sample after Key
On is serviced (see Key On latency), and by writes to the register (see R/W below).<br/>
The bits get SET when the voice has read the last halfword of a block with the
LOOP-END flag in ADPCM header.bit0. The end of the block is still to be played
then (see When a voice reads its data).<br/>
Some emulators do not implement this register.<br/>

#### R/W
Key On and Key Off should be treated as write-only. Reading returns the most
recently written 32bit value, which doesn't provide any status information about
whether sound is on or off.<br/>
Writing any value to ENDX0 or ENDX1 clears that register. For a moment, less than one
44.1kHz cycle, the written value can still be read back.<br/>



##   SPU Noise Generator
#### `0x1f801d94`: `NON0` (voice 0..15 noise enable)
```
  0-15  Voice 0..15 Noise (0=ADPCM, 1=Noise)
```

#### `0x1f801d96`: `NON1` (voice 16..23 noise enable)
```
  0-7   Voice 16..23 Noise (0=ADPCM, 1=Noise)
  8-15  Not used
```

#### SPU Noise Generator
The signed 16bit output Level is a 16bit LFSR, updated on each noise clock:<br/>
```
  ParityBit = NoiseLevel.Bit15 xor Bit12 xor Bit11 xor Bit10 xor 1
  NoiseLevel = NoiseLevel*2 + ParityBit
```
The noise clock runs on a period of (20000h SHR NoiseShift) samples at 44.1kHz.
The period is split into four quarters; the LFSR is clocked at the start of
each quarter, and clocked once more halfway into Step (0..3) of the quarters:<br/>
```
  Step=0  clocks at 0/8, 2/8, 4/8, 6/8 of the period        (4 per period)
  Step=1  clocks at 0/8, 1/8, 2/8, 4/8, 6/8                 (5 per period)
  Step=2  clocks at 0/8, 1/8, 2/8, 4/8, 5/8, 6/8            (6 per period)
  Step=3  clocks at 0/8, 1/8, 2/8, 3/8, 4/8, 5/8, 6/8       (7 per period)
```
So the gap between clocks is always either 1/4 or 1/8 of the period, and the
average rate is (4+Step)/(20000h SHR NoiseShift) clocks per
sample. The LFSR is clocked at most once per sample, so at NoiseShift=0Fh every
Step setting clocks it on every sample.<br/>
The LFSR sequence has a period of 65535 clocks (FFFFh is the lock-up state that
the sequence never enters). Clearing ATTR bit15 does not reset the noise
generator.<br/>
In Noise mode, the Voice 1/3 capture buffers receive the full 16bit noise
level scaled by the envelope, (NoiseLevel*ENVX) SAR 15, not a 1bit signal.<br/>
Note that the Noise frequency is solely controlled by the Shift/Step values in
the ATTR register. The ADPCM Sample Rate has absolutely no effect on noise. So
when using noise for multiple voices, all of them are forced to the same
frequency. The only workaround is to store a random ADPCM pattern in SPU RAM,
which can then be used with any desired sample rate(s).<br/>



##   SPU Control and Status Register
#### `0x1f801daa`: `ATTR` (common attribute register)
```
  15    SPU Enable                  (0=Off, 1=On)       (Don't care for CD Audio)
  14    Mute SPU                    (0=Mute, 1=Unmute)  (Don't care for CD Audio)
  13-10 Noise Frequency Shift       (0..0Fh = Low .. High Frequency)
  9-8   Noise Frequency Step        (0..03h = Step "4,5,6,7")
  7     Reverb Master Enable        (0=Disabled, 1=Enabled)
  6     IRQ9 Enable                 (0=Disabled/Acknowledge, 1=Enabled; only when Bit15=1)
  5-4   Sound RAM Transfer Mode     (0=Stop, 1=ManualWrite, 2=DMAwrite, 3=DMAread)
  3     I2SB (PIO)    Reverb Enable (0=Off, 1=On)
  2     I2SA (CD-ROM) Reverb Enable (0=Off, 1=On) (for CD-DA and XA-ADPCM)
  1     I2SB (PIO)    Input Enable  (0=Off, 1=On)
  0     I2SA (CD-ROM) Input Enable  (0=Off, 1=On) (for CD-DA and XA-ADPCM)
```
STATX shows a change to bit0-5 from the next 44.1kHz cycle on. After writing to
ATTR, it is usually recommended to wait until the LSBs of STATX are updated
accordingly.
Before setting a new Transfer Mode, it is recommended to set the "Stop" mode
first, and again to wait until Stop is applied in STATX.<br/>
Every write to ATTR with Transfer Mode 1 starts a manual write of what is in the
Fifo, even if the mode was 1 already. Setting "Stop" doesn't end a manual write
that is running. Transfer Modes 2 and 3 discard the contents of the Fifo, and
ignore writes to it.<br/>
Bit14=0 silences the voices after their envelope, and takes full effect within
one sample, as does setting it again. The voices keep playing, and the capture
buffers of voices 1 and 3 still receive them. Muted voices do
not feed the reverb either, but the reverb output itself is not muted, and
neither is CD Audio.<br/>
Bit15=0 ends the voices, each at its place in the 44.1kHz cycle (see When a
register write counts): the envelope is 0 from there on, and stays 0 when the bit
is set again, until the next Key On. So clearing it for less than a cycle can
end all of them, some or none. A Key On written while the bit is 0 still restarts the
readout at the start address and clears the ENDX bit. The voice stays silent,
though, unless the bit is set again by the voice's place in the 44.1kHz cycle in
which the Key On is serviced, about 1 to 3 cycles after the write.<br/>
While Bit15=0, IRQ9 is acknowledged and does not occur. DMA started in either
direction waits until the bit is set (with the DMA transfer mode still
selected), and STATX.Bit7 stays 0. A DMA write already running stops. Manual
writes through the Fifo work. The voices keep reading ADPCM blocks at their
current pitch. These also continue while Bit15=0:<br/>

- the capture buffers (voices 1 and 3 receive zeros, CD Audio is captured as
  before)
- the noise generator
- volume sweeps
- if Bit7=1, the reverb writes to its work area
- reverb and CD Audio at the output, at the same level and with the Main Volume
  applied as usual (reverb tested on SCPH-1001 with Bit7=0; CD Audio on SCPH-5501
  and SCPH-7001 with a sound map, not with CD-DA)

#### `0x1f801dae`: `STATX` (status register, read-only)
```
  15-12 Unknown/Unused (seems to be usually zero)
  11    Writing to First/Second half of Capture Buffers (0=First, 1=Second)
  10    Manual Write Busy Flag           (0=Ready, 1=Busy)
  9     Data Transfer DMA Write Request  (0=No, 1=Yes)
  8     Data Transfer DMA Read Request   (0=No, 1=Yes)
  7     Data Transfer DMA Read/Write Request (Bit8 or Bit9)
  6     IRQ9 Flag                        (0=No, 1=Interrupt Request)
  5-0   Current SPU Mode   (same as ATTR.Bit5-0, but, applied a bit delayed)
```
The register is updated once per 44.1kHz cycle. Anything shorter than that
may not show at all, such as the busy flag of a short manual write.<br/>
When switching ATTR to DMA-read mode, status bit8 and bit7 aren't set
immediately. The SPU first fills the Fifo with 32 halfwords, and the bits show two
or three 44.1kHz cycles after the ATTR write. When switching directly from
DMA-write mode, bit7 stays set. In DMA-write mode, bit9 and bit7 show together with
the mode.<br/>
In DMA-write mode the opposite happens at the end of a transfer. When the DMA
channel reports completion (CHCR bit24 clear), the last 50-60 bytes of the
block have not been written to Sound RAM yet. Bits 7 and 9 fall once data is in
the Fifo. They rise together roughly 1150-2000 CPU cycles after CHCR goes idle,
once the last write to Sound RAM is done. Leaving transfer mode (writing ATTR
bits 5-4) before that loses the tail of the block: those bytes are never
written, and the old contents remain.<br/>
Bit10 is for manual writes only. It does not change at any point of a DMA write,
so it cannot be used to wait for the end of one. Polling bit7 right after CHCR
goes idle can also fail for a short block, which can finish on the DMA side
before bits 7 and 9 have fallen (a 32-halfword block can clear CHCR within about
40 cycles). The poll may then pass at once and lose most of the block. Wait for
bit7 to read 0 and then 1. For a block of 128 halfwords, polling bit7 after CHCR
goes idle keeps every byte. A polling loop should have an upper bound, as
emulators may never set the bit.<br/>
Bit11 indicates if data is currently written to the first or second half of the
four 1K-byte capture buffers (for CD Audio left/right, and voice 1/3). Note:
Bit11 stops changing with most invalid RAM sizes in Port 1F801DACh, see there.<br/>
The STATX register should be treated as read-only. Writing is possible, but the
written value can be read back only for a short moment before the hardware
overwrites it.<br/>



##   SPU Memory Access
#### `0x1f801da6`: `TSA` (transfer start address)
```
  15-0  Address in sound buffer divided by eight
```
Used for manual write and DMA read/write of SPU memory. Writing to this register
stores the written value in 1F801DA6h. It also stores the value, multiplied by
8, in another internal "current address" register. That internal register
increments during transfers, but the 1F801DA6h value does not.<br/>

#### `0x1f801da8`: `DATA?` (data write FIFO)
```
  15-0  Data (max 32 halfwords)
```
Used for manual write. Halfwords written here stay in the Fifo until ATTR is
written with Transfer Mode 1, which transfers them, or with 2 or 3, which discards
them. If the mode was set first, and the data is written
after that, nothing is transferred. Halfwords written while a transfer is running
are transferred along with it. Writing TSA doesn't clear the Fifo. The TSA value
at the time of the transfer counts, even when TSA is changed during the
transfer.<br/>
When the Fifo already holds 32 halfwords, further writes are ignored.<br/>
Reading returns the last halfword that the CPU has written here, in any Transfer
Mode. It doesn't read SPU RAM.<br/>
Measured on SCPH-1001, SCPH-5501, SCPH-7001.<br/>

#### Transfer Speed
In each 44.1kHz cycle (300h clock cycles), the SPU handles the 24 voices one after
another, 24 clock cycles each, and spends 192 clock cycles on other things after
voice 0.
Along with each voice it can transfer one halfword to or from SPU RAM. That's up
to 24 halfwords per 44.1kHz cycle, for manual writes and for DMA.<br/>
A DMA block of 10h words fills the whole Fifo. The SPU requests the next block
when the Fifo is empty (write) or full (read), so it transfers nothing while the
CPU side moves the block. With the usual DEV4 settings, long
transfers take about 1110 clock cycles per block for writes, and about 1160 for
reads.<br/>
The Fifo has no room for blocks of more than 10h words. When writing, only the
first 10h words of each block arrive in SPU RAM. When reading, the last halfword
from the Fifo is repeated.<br/>
Smaller blocks arrive completely, and are not much slower: 80h words take 7900 to
9000 clock cycles to write with blocks of 1, 2, 4, 8 or 10h words. Reads take about
8300 with blocks of 10h words, and 12200 with 1 word.<br/>
SyncMode=0 works as well, with or without Bit28 of D4\_CHCR: BC words are moved as
one block, with the same limit of 10h words. That takes about 4.1 clock cycles per
word for writes (DEV4=200931E1h) and 8.25 for reads (DEV4=220931E1h), plus about 45.
As with other blocks, the last halfwords of a write are still in the Fifo then.
D4\_MADR and D4\_BCR stay unchanged, except with Chopping.<br/>
Don't use Chopping in SyncMode=1: a write with D4\_CHCR=01000301h locks up SCPH-1001
and SCPH-5501. On SCPH-7001 the CPU goes on, but the transfer never starts.<br/>
Measured on SCPH-1001, SCPH-5501, SCPH-7001.<br/>

#### `0x1f801dac`: `RAM_CTRL?` (SPU RAM size control)
```
  0     Unknown
  1     Enable bank on /OE1 and /WE1 (0=disable, 1=enable)
  2-3   RAM chip size                (0=invalid, 1=512KB, 2=2MB, 3=invalid)
  4-15  Unknown
```
Possible values for bits 1-3 are:<br/>
```
  010 = 512KB total (512KB bank on /OE0)
  011 = 1MB total   (512KB bank on /OE0 + 512KB bank on /OE1)
  100 = 2MB total   (2MB bank on /OE0)
  101 = 4MB total   (2MB bank on /OE0 + 2MB bank on /OE1)
  others = invalid
```
This register is uninitialized on power-on and must be explicitly set to 0004h
before accessing SPU RAM. That value selects a single 512KB bank, the
configuration used on all known retail, devkit and arcade hardware.<br/>
When using values other than 0004h, the addressing unit used by address/pointer
registers is adjusted accordingly (16 bytes for 1MB, 32 for 2MB, 64 for 4MB).<br/>
An invalid chip size (bits 2-3 = 0 or 3) stops the capture buffer pointers from
advancing (see STATX bit 11). Bits 2-3 = 3 freezes them on SCPH-1000, SCPH-5501
and SCPH-7001; bits 2-3 = 0 freezes them on SCPH-5501 and SCPH-7001 but not on
SCPH-1000.<br/>
Sony ZN-1 and ZN-2 arcade boards have an unpopulated footprint for a second
bank, selected by a solder jumper readable at 1FA10200h bit 2; the Capcom ZN
titles examined (tgmj, sfex2p) write 0004h regardless of that jumper.<br/>
The following is preliminary, from tests on modified consoles.
SPU RAM may be upgraded on motherboard revisions that use the standalone 100-pin
SPU. Having multiple banks is electrically unsafe, though: the SPU selects *both*
banks at once in single-bank mode, creating potential bus conflicts. PU-22 and
later board versions merged the SPU and CD-ROM into one chip. That chip lacks the
additional chip selects and address lines required for this modification.<br/>


#### SPU RAM Manual Write
- Be sure that SPU.RAM\_CTRL is set to 0004h<br/>
- Set ATTR to "Stop" (and wait until it is applied in STATX)<br/>
- Set the transfer address<br/>
- Write 1..32 halfword(s) to the Fifo<br/>
- Set ATTR to "Manual Write" (and wait until it is applied in STATX)<br/>
- After that wait, also wait until Transfer Busy in STATX goes off<br/>

For multi-block transfers, repeat the last three steps above. Games rarely do
that, but the BIOS intro does. ATTR must be written again for each block, although
its value doesn't change. Waiting for the ATTR write to be applied in STATX does
not work in that case, since ATTR was already in manual write mode from the
previous block. The busy flag may also not be set yet, or never be set if the
block is short. One must instead use a hardcoded delay. 900h cycles are enough for
32 halfwords. The BIOS uses a much longer delay.<br/>

#### SPU RAM DMA-Write
- Be sure that SPU.RAM\_CTRL is set to 0004h<br/>
- Set ATTR to "Stop" (and wait until it is applied in STATX)<br/>
- Set the transfer address<br/>
- Set ATTR to "DMA Write" (and wait until it is applied in STATX)<br/>
- Start DMA4 at CPU Side (blocksize=10h, control=01000201h)<br/>
- Wait until DMA4 finishes (at CPU side)<br/>

#### SPU RAM Manual-Read
SPU RAM can only be read by DMA. Reading DATA doesn't work, see there.<br/>

#### SPU RAM DMA-Read (stable reading, with DEV4\_CTRL.bit24-27 = 2 or more)
- Be sure that DEV4\_CTRL is set to 220931E1h (bit24-27 MUST be 2 or more)<br/>
- Be sure that SPU.RAM\_CTRL is set to 0004h<br/>
- Set ATTR to "Stop" (and wait until it is applied in STATX)<br/>
- Set the transfer address<br/>
- Set ATTR to "DMA Read" (and wait until it is applied in STATX)<br/>
- Start DMA4 at CPU Side (blocksize=10h, control=01000200h)<br/>
- Wait until DMA4 finishes (at CPU side)<br/>

With bit 29 of DEV4\_CTRL set, /RD is active for (bits 24-27)+1 cycles per halfword.
Three cycles work on every console tested. With two (bits 24-27 = 1), SCPH-5501
still reads correct data, SCPH-1001 and SCPH-7001 don't. The BIOS value 200931E1h
gives one, which is enough for writes only.<br/>
With bit 29 cleared, the length is Read Delay (bits 4-7) plus 1, and three cycles
are needed there too. With 000931E1h that works, but a block of 10h words takes
about 680 clock cycles, against 177 with 220931E1h.<br/>
Measured on SCPH-1001, SCPH-5501, SCPH-7001.<br/>

#### SPU RAM DMA-Read (unstable reading, with DEV4\_CTRL.bit24-27 = zero)
This section describes some read errors that occur with this setting, and some
ways to work around them.<br/>
```
  Below problems (and workarounds) are those of DEV4_CTRL.bit24-27 = zero, with
  bit29 set.
  Ie. below info describes what happens when DEV4_CTRL is mis-initialized.
  Normally one should set DEV4_CTRL=220931E1h (and can ignore below info).
```
With DEV4\_CTRL.bit24-27=zero, reading SPU RAM via DMA does not work properly:<br/>
The first received halfword within each block is FFFFh. So with a DMA blocksize
of 10h words (=20h halfwords), the following is received:<br/>
```
  1st block:   FFFFh, halfwords[00h..1Eh]
  2nd block:   FFFFh, halfwords[20h..3Eh]
  etc.
```
That would theoretically match the SPU Fifo Size. But because of the inserted
FFFFh value, the last Fifo entry isn't received, ie. halfword\[1Fh,3Fh\] are
lost. As a workaround, one can increase the DMA blocksize to 11h words. Then the
following is received:<br/>
```
  1st block:   FFFFh, halfwords[00h..1Eh], twice halfword[1Fh]
  2nd block:   FFFFh, halfwords[20h..3Eh], twice halfword[3Fh]
  etc.
```
This time all data is received, but after the transfer, software must still
remove the FFFFh values and the duplicated halfwords. Aside from the inserted
FFFFh values, there are occasionally some unstable halfwords ORed by FFFFh (or
ORed by other garbage values). This can be fixed by using "rep2" mode, which
then receives:<br/>
```
  1st block:   FFFFh, halfwords[00h,00h,..0Eh,0Eh], triple halfword[0Fh]
  2nd block:   FFFFh, halfwords[10h,10h,..1Eh,1Eh], triple halfword[1Fh]
  etc.
```
Again, remove the first halfword (FFFFh) and the last halfword, then AND the
duplicated halfwords together. Unstable values occur only every 32 halfwords or
so, probably when the SPU is simultaneously reading ADPCM data. They never occur
on two continuous halfwords. So even if one halfword was ORed by garbage, the
other halfword is always correct, and the result of the ANDed halfwords is 100%
stable.<br/>
Note: The unstable reading does not always occur. When resetting the PSX a
couple of times, it occasionally boots up with totally stable reading. There is
no known way to activate the stable "mode" via I/O ports, so the stable/unstable
behaviour does eventually depend on internal clock dividers/multipliers, and
whether they are starting in sync with the CPU or not.<br/>
Caution: The "rep2" trick cannot be used in combination with reverb, because
the reverb work area address scales with the RAM\_CTRL size setting too.<br/>

#### Alternate RAM\_CTRL setting behavior on 512KB RAM
When setting RAM\_CTRL to values other than 0004h on a stock console fitted with
a single 512KB bank, the following erratic SPU RAM writing behavior can be
observed:<br/>
```
  Bits 1-3_______Halfwords in Fifo________Written to consecutive SPU RAM halfwords__
  010 (512KB)    A,B,C,D,E,F,G,H          A,B,C,D,E,F,G,H
  011 (1MB)      A,B,C,D,E,F,G,H          A,C,E,G (earlier boards) or B,D,F,H (later boards)
  100 (2MB)      A,B,C,D,E,F,G,H          D,H
  101 (4MB)      A,B,C,D,E,F,G,H          G (earlier boards) or H (later boards)
  others         A,B,C,D,E,F,G,H          H
```
Each setting writes one halfword per group of 2, 4 or 8 halfwords.<br/>
Invalid settings only use the last halfword, except on some early consoles,
where bits 1-3 = 000 writes the 1st, 2nd and 3rd halfword and 001 writes the
1st, 3rd and 5th, each at four-halfword spacing.<br/>
Note: The above results apply to WRITE mode. In READ mode, the register causes
the same halfword to be read 2/4/8 times (for 1/2/4MB).<br/>
Both patterns are aliasing: the SPU keeps generating addresses for the configured
size, and the 512KB chip ignores the address lines it does not have, so
consecutive halfwords land on the same location. Reads from the absent second
bank return FFFFh on SCPH-1000 (separate SPU) and 0000h on SCPH-7001 (combined
SPU/CD-ROM chip).<br/>

##   SPU Interrupt
#### `0x1f801da4`: `IRQA` (IRQ address)
```
  15-0  Address in sound buffer divided by eight
```
See also: ATTR (IRQ enable/disable/acknowledge) and STATX (IRQ flag).<br/>

#### Voice Interrupt
Triggers an IRQ when a voice reads ADPCM data from the IRQ address.<br/>
Key Off doesn't stop ADPCM: all voices are permanently reading data from SPU
RAM. They do so even in Noise mode, even if the Voice Volume is zero, and even
if the ADSR pattern has finished the Release period. So even inaudible voices
can trigger IRQs. To prevent unwanted IRQs, set VxPitch to zero for all unused
voices (which does stop them), or set them to an endlessly looped dummy ADPCM
block. New VxPitch values, and pitch modulation, are also applied to inaudible
voices (as measured on SCPH-1000, SCPH-1001, SCPH-5501, SCPH-7001).<br/>
The IRQ address can select the first or the second half of a 16-byte ADPCM block.
The SPU compares it with the address of each halfword it reads. It reads the
block header again for each 44.1kHz cycle, so the first half (+0) matches as
long as the voice reads that block: the IRQ comes back as soon as IRQ9 is
enabled again. The second half (+8) matches only while the voice reads samples
12 to 15, which are in the halfword at +8. Voices read ahead, so the IRQ comes a
few samples before the data is heard (see When a voice reads its data). A voice
stopped by VxPitch=0000h keeps matching the start of the block it has stopped
reading in, so the IRQ address must not be there.
Measured on SCPH-1000, SCPH-1001, SCPH-5501 and SCPH-7001.<br/>
The interrupt occurs when the address is read. Within each 44.1kHz cycle the SPU
reads for voice 0 first, for voice 1 216 CPU clock cycles later, and for each
next voice 24 cycles after the one before. STATX shows the IRQ9 flag when it is
refreshed, once per 44.1kHz cycle, right before voice 1 reads. That is almost one
cycle after the interrupt for voice 1, and about 1/4 for voices 0 and 23, so an
interrupt handler that reads STATX early on may still see the flag at 0. The Enable bit counts at the
read, so setting it later than that misses this one. To see the IRQ again for
the same halfword, it must be enabled at least 2 cycles before the voice goes on
to the next halfword (+8) or block (+0).<br/>
After Key On, the voice reads the header of the first block before the note
starts: with the IRQ address there, STATX shows the IRQ 3 cycles before the first step
of the Attack phase, at any PITCH, including 0. Both measured on SCPH-1001,
SCPH-5501 and SCPH-7001.<br/>

#### Capture Interrupt
Setting the IRQ address to 0000h..01FFh (aka byte address 00000h..00FFFh) will
trigger IRQs on writes to the four capture buffers. Each of the four buffers
contains 400h bytes (=200h samples), so the IRQ rate will be around 86.13Hz
(44100Hz/200h).<br/>
CD-Audio capture is always active, even if CD-Audio output is disabled in ATTR,
and even if the drive door is open. Voice capture is always active too: IRQs
occur in the buffers of voice 1 and 3 with all voices off, and the buffer of
voice 1 fills with zeros after ATTR.Bit15=0 has ended the voice.<br/>
Capture IRQs depend on the RAM size in 1F801DACh. None occurred with 0000h,
000Ch and 000Eh. With 0002h they occurred only on SCPH-1000, not on SCPH-1001,
SCPH-5501 and SCPH-7001. With 0006h, 0008h and 000Ah they occur at the same
rate, but only for lower IRQ addresses. The limits are 100h, 80h and 40h, going
by the larger address unit; only 80h was pinned down exactly. Changing from a
larger valid size to a smaller one, such as 000Ah to 0008h, sometimes stopped
them, and writing 0004h did not always bring them back.<br/>

#### Reverb Interrupt
Reverb also triggers interrupts if the IRQ address is located in the reverb
buffer area. Every address the reverb formula reads or writes is compared
against the IRQ address. That makes 28 addresses per 22050Hz step: the 20 reads,
including the [mLSAME-2] style ones, and the 8 writes. The write addresses
trigger even when reverb master enable (1F801DAAh.bit7) is cleared and nothing
is written. Reverb accesses match only one of the four halfwords in the 8-byte
unit the IRQ address register selects. While the access lasts, the flag comes
back immediately after an acknowledge, for about one 44100Hz cycle.<br/>

#### Data Transfers
Transfers to/from SPU RAM also trigger SPU interrupts, by DMA4 as well as by
manual write. The SPU compares the IRQ address with its current transfer address
all the time, even when nothing is being transferred:<br/>

- Writing the IRQ address to TSA triggers an IRQ, and so does the reverse, or
  enabling IRQ9 later on while the two are the same.
- After a write, the transfer address stays at the end of the transferred data. An
  IRQ address right after that data triggers an IRQ, too.
- DMA reads run 32 halfwords ahead, even before DMA4 is started, and the transfer
  address stays there. IRQs come for up to 40h bytes after the data that was read.
- While the transfer address is at the IRQ address, the IRQ comes back after each
  acknowledge. Set TSA to another address to stop that.

The transfer address must be exactly the IRQ address, not only in the same 8 bytes.
STATX shows the IRQ9 flag when it is refreshed, as with voices. Measured on SCPH-1001,
SCPH-5501 and SCPH-7001.<br/>

#### Note
SPU interrupts are most frequently used for SPU-ADPCM streaming (overwriting
chunks of an endlessly looping sample in-place) and somewhat less commonly to
synchronize CD audio capture. Games that rely on SPU interrupts include (not
exhaustive):<br/>

- Metal Gear Solid (dialogue streaming)
- Dance Dance Revolution from 3rdMIX onwards (music streaming during gameplay)
- Um Jammer Lammy (CD capture + reverb buffer streaming, for audio effects)
- Legend of Mana
- Hercules (lip sync in the memory card loading screen)
- Tokimeki Memorial 2
- Crash Team Racing (lip sync, requires capture buffers)
- The Misadventures of Tron Bonne (dialogue streaming)
- Need For Speed 3



##   SPU Reverb Registers
#### Reverb Volume and Address Registers (R/W)
```
Reverb preset registers:
  1F801DC0h dAPF1    disp    Reverb APF Offset 1
  1F801DC2h dAPF2    disp    Reverb APF Offset 2
  1F801DC4h vIIR     volume  Reverb Reflection Volume 1
  1F801DC6h vCOMB1   volume  Reverb Comb Volume 1
  1F801DC8h vCOMB2   volume  Reverb Comb Volume 2
  1F801DCAh vCOMB3   volume  Reverb Comb Volume 3
  1F801DCCh vCOMB4   volume  Reverb Comb Volume 4
  1F801DCEh vWALL    volume  Reverb Reflection Volume 2
  1F801DD0h vAPF1    volume  Reverb APF Volume 1
  1F801DD2h vAPF2    volume  Reverb APF Volume 2
  1F801DD4h mLSAME   src/dst Reverb Same Side Reflection Address 1 Left
  1F801DD6h mRSAME   src/dst Reverb Same Side Reflection Address 1 Right
  1F801DD8h mLCOMB1  src     Reverb Comb Address 1 Left
  1F801DDAh mRCOMB1  src     Reverb Comb Address 1 Right
  1F801DDCh mLCOMB2  src     Reverb Comb Address 2 Left
  1F801DDEh mRCOMB2  src     Reverb Comb Address 2 Right
  1F801DE0h dLSAME   src     Reverb Same Side Reflection Address 2 Left
  1F801DE2h dRSAME   src     Reverb Same Side Reflection Address 2 Right
  1F801DE4h mLDIFF   src/dst Reverb Different Side Reflect Address 1 Left
  1F801DE6h mRDIFF   src/dst Reverb Different Side Reflect Address 1 Right
  1F801DE8h mLCOMB3  src     Reverb Comb Address 3 Left
  1F801DEAh mRCOMB3  src     Reverb Comb Address 3 Right
  1F801DECh mLCOMB4  src     Reverb Comb Address 4 Left
  1F801DEEh mRCOMB4  src     Reverb Comb Address 4 Right
  1F801DF0h dLDIFF   src     Reverb Different Side Reflect Address 2 Left
  1F801DF2h dRDIFF   src     Reverb Different Side Reflect Address 2 Right
  1F801DF4h mLAPF1   src/dst Reverb APF Address 1 Left
  1F801DF6h mRAPF1   src/dst Reverb APF Address 1 Right
  1F801DF8h mLAPF2   src/dst Reverb APF Address 2 Left
  1F801DFAh mRAPF2   src/dst Reverb APF Address 2 Right
  1F801DFCh vLIN     volume  Reverb Input Volume Left
  1F801DFEh vRIN     volume  Reverb Input Volume Right

Other SPU registers that affect reverb:
  1F801D84h EVOLL    volume  Reverb Output Volume Left
  1F801D86h EVOLR    volume  Reverb Output Volume Right
  1F801DA2h ESA      base    Reverb Work Area Start Address in Sound RAM
```
All volume registers are signed 16bit (range -8000h..+7FFFh).<br/>
All src/dst/disp/base registers are addresses in SPU memory (divided by 8). The
src/dst registers are relative to the current buffer address. The disp registers
are relative to src registers. The base register defines the start address of
the reverb buffer. The end address is fixed, at 7FFFEh. Writing a value to ESA
also sets the current buffer address to that value. Written after the
left side has run and before the right one does (see When a register write counts), the left side starts one sample
(2 bytes) further in the new area. Written after the right side, but before the buffer address goes
on, both do.<br/>
There is no ESA value that disables the reverb unit. It also runs with
ESA=0000h..0200h (from the capture buffers on), and with ESA=FFFFh (a work area
of 8 bytes), as measured on SCPH-1001, SCPH-5501, SCPH-7001.<br/>
ESA is the register other documents call mBASE. The work area is ESA\*8 to
7FFFFh, whatever the other reverb registers need: the buffer address steps
through all of it and wraps back to ESA\*8, so every cell in the area gets
written. Writes stay at or above ESA\*8 only while every write offset fits the
area; reads with a negative offset are always below it (see the Reverb Formula
notes).<br/>

#### `0x1f801d98`: `EON0` (voice 0..15 echo/reverb enable)
```
  0-15  Voice 0..15 Destination (0=To Mixer, 1=To Mixer and to Reverb)
```

#### `0x1f801d9a`: `EON1` (voice 16..23 echo/reverb enable)
```
  0-7   Voice 16..23 Destination (0=To Mixer, 1=To Mixer and to Reverb)
  8-15  Not used
```
Sets reverb for the channel. The bits are not cleared by hardware: they read
back unchanged after the sample ends (ENDX set, ENVX 0) and after key-off, and
the next key-on feeds the reverb again without rewriting them. The reverb input
is the voice output, so it goes silent when the voice does (measured on
SCPH-1001 and SCPH-9002).<br/>
In Reverb mode, the voice is output both normally (immediately) and via Reverb
(delayed).<br/>

#### Reverb Bits in ATTR Register (R/W)
The ATTR register contains a Reverb Master Enable flag, and Reverb Enable flags
for External Audio input and CD Audio input.<br/>
When the Reverb Master Enable flag is cleared, the SPU stops writing any data
to the Reverb buffer. That is useful when zero-filling the reverb buffer: it
ensures that already-zero values aren't overwritten by still-nonzero values.<br/>
However, the Reverb Master Enable flag does not disable output from the Reverb
buffer to the speakers. That might be useful to output uncompressed 22050Hz
samples. Otherwise, to disable the buffer output, set the Reverb Output volume
to zero and/or zerofill the reverb buffer.<br/>



##   SPU Reverb Formula
#### Reverb Formula
```
  ___Input from Mixer (Input volume multiplied with incoming data)_____________
  Lin = vLIN * LeftInput    ;from any channels that have Reverb enabled
  Rin = vRIN * RightInput   ;from any channels that have Reverb enabled
  ____Same Side Reflection (left-to-left and right-to-right)___________________
  [mLSAME] = (Lin + [dLSAME]*vWALL - [mLSAME-2])*vIIR + [mLSAME-2]  ;L-to-L
  [mRSAME] = (Rin + [dRSAME]*vWALL - [mRSAME-2])*vIIR + [mRSAME-2]  ;R-to-R
  ___Different Side Reflection (left-to-right and right-to-left)_______________
  [mLDIFF] = (Lin + [dRDIFF]*vWALL - [mLDIFF-2])*vIIR + [mLDIFF-2]  ;R-to-L
  [mRDIFF] = (Rin + [dLDIFF]*vWALL - [mRDIFF-2])*vIIR + [mRDIFF-2]  ;L-to-R
  ___Early Echo (Comb Filter, with input from buffer)__________________________
  Lout=vCOMB1*[mLCOMB1]+vCOMB2*[mLCOMB2]+vCOMB3*[mLCOMB3]+vCOMB4*[mLCOMB4]
  Rout=vCOMB1*[mRCOMB1]+vCOMB2*[mRCOMB2]+vCOMB3*[mRCOMB3]+vCOMB4*[mRCOMB4]
  ___Late Reverb APF1 (All Pass Filter 1, with input from COMB)________________
  Lout=Lout-vAPF1*[mLAPF1-dAPF1], [mLAPF1]=Lout, Lout=Lout*vAPF1+[mLAPF1-dAPF1]
  Rout=Rout-vAPF1*[mRAPF1-dAPF1], [mRAPF1]=Rout, Rout=Rout*vAPF1+[mRAPF1-dAPF1]
  ___Late Reverb APF2 (All Pass Filter 2, with input from APF1)________________
  Lout=Lout-vAPF2*[mLAPF2-dAPF2], [mLAPF2]=Lout, Lout=Lout*vAPF2+[mLAPF2-dAPF2]
  Rout=Rout-vAPF2*[mRAPF2-dAPF2], [mRAPF2]=Rout, Rout=Rout*vAPF2+[mRAPF2-dAPF2]
  ___Output to Mixer (Output volume multiplied with input from APF2)___________
  LeftOutput  = Lout*EVOLL
  RightOutput = Rout*EVOLR
  ___Finally, before repeating the above steps_________________________________
  BufferAddress = MAX(ESA, (BufferAddress+2) AND 7FFFEh)
  Wait one 22050Hz cycle, then repeat the above stuff
```

#### Notes
The values written to memory are saturated to -8000h..+7FFFh.<br/>
The multiplication results are divided by +8000h, to fit them to 16bit range.<br/>
All memory addresses are relative to the current BufferAddress. The offset
(register\*8, minus 2 or minus dAPFn\*8 where the formula says so) is taken as
a 19bit value, so 0000h-2 is 7FFFEh, and the address wraps only once, at the
top of sound RAM:
```
  Addr = BufferAddress + (Offset AND 7FFFFh)
  IF Addr > 7FFFFh THEN Addr = (Addr - 80000h + ESA*8) AND 7FFFEh
```
An offset up to the work area size wraps back to ESA\*8 as expected. A larger
offset does not wrap again: the address is below ESA\*8, and writes there
overwrite whatever is stored. With ESA=FFFEh and the Space Echo registers,
writes land at 01170h, 02300h, 03CF0h, 056E0h, 08288h, 0AF50h, 0D168h and
0F690h. A negative offset always carries, so it reads one work area size below
the intended address. With mLDIFF=0000h (Room, Chaos Echo, Delay), [mLDIFF-2]
reads BufferAddress-2-size, outside the work area. So does [mxAPFn-dAPFn] when
dAPFn is larger than mxAPFn. Accesses below ESA\*8 also match the SPU IRQ
address. Measured on SCPH-1001, SCPH-5501, SCPH-7001 and SCPH-9002.<br/>
All data in the Reverb buffer consists of signed 16bit samples. The Left and
Right Reverb Buffer addresses should be chosen so that one half of the buffer
contains Left samples, and the other half Right samples. The data is then
L,L,L,L,... R,R,R,R,... and not interlaced like L,R,L,R,... During operation,
when the buffer address increases, the Left half will overwrite the older
samples of the Right half, and vice versa.<br/>
The reverb hardware spends one 44100Hz cycle on left calculations, and the next
44100Hz cycle on right calculations. The above formula differs from that: it
shows left/right simultaneously at 22050Hz.<br/>

#### Reverb Disable
ATTR.bit7=0 disables writes to the reverb buffer, but reads from the reverb buffer
still occur. If vAPF2 is zero, the unit simply reads "Lout=[mLAPF2-dAPF2]" and
"Rout=[mRAPF2-dAPF2]". If vAPF2 is nonzero, it additionally uses data from APF1.
If vAPF1 and vAPF2 are both nonzero, it also uses data from COMB. However, the
SAME/DIFF stages aren't used when reverb is disabled.<br/>

#### Bug
vIIR works only in range -7FFFh..+7FFFh. When set to -8000h, the input is still
multiplied by -1.0, but the old value [mLSAME-2] is multiplied by -2.0 instead of
+2.0. If the old value is -8000h as well, then it counts as zero.<br/>
The other registers have no such effect. vLIN/vRIN=-8000h (as used by the
standard Room preset), vWALL and vCOMBn multiply by -1.0. vAPF1/vAPF2 are used
with both signs, and "-vAPFn" for -8000h is +7FFFh.<br/>

#### Reverb Precision
This is what the hardware computes, bit for bit. Each product keeps one bit more
than the result. The products of a stage are added up without any limit. The sum
is divided by two and saturated once, at the end of the stage. SAR rounds
towards minus infinity.<br/>
```
  Sat(x) = MinMax(x SAR 1, -8000h, +7FFFh)
  ___Input (Lin is the output of the 44100Hz to 22050Hz filter)________________
  Same = Sat((Lin*vLIN SAR 14) + ([dLSAME]*vWALL SAR 14))
  Diff = Sat((Lin*vLIN SAR 14) + ([dRDIFF]*vWALL SAR 14))
  ___Same Side and Different Side Reflection___________________________________
  k = (8000h-vIIR) AND NOT 1
  [mLSAME] = Sat((Same*vIIR SAR 14) + ([mLSAME-2]*k SAR 14))
  [mLDIFF] = Sat((Diff*vIIR SAR 14) + ([mLDIFF-2]*k SAR 14))
  ___Comb Filter and APF1, one sum_____________________________________________
  a = [mLAPF1-dAPF1]
  Lout = Sat(([mLCOMB1]*vCOMB1 SAR 14) + ([mLCOMB2]*vCOMB2 SAR 14)
           + ([mLCOMB3]*vCOMB3 SAR 14) + ([mLCOMB4]*vCOMB4 SAR 14)
           + (a*(-vAPF1) SAR 14))
  [mLAPF1] = Lout
  ___Second half of APF1, and APF2, one sum____________________________________
  b = [mLAPF2-dAPF2]
  Lout = Sat((Lout*vAPF1 SAR 14) + a*2 + (b*(-vAPF2) SAR 14))
  [mLAPF2] = Lout
  ___Second half of APF2_______________________________________________________
  Lout = Sat((Lout*vAPF2 SAR 14) + b*2)      ;to the 22050Hz to 44100Hz filter
```
The right side is the same with the right side's registers (and with dLDIFF in
mRDIFF). For vIIR=-8000h see above. EVOL is applied after the filter to 44100Hz,
see SPU Mixer.<br/>
Measured on SCPH-1000, SCPH-1001, SCPH-5501 and SCPH-7001, by filling the work
area with random numbers, and reading back what the reverb unit wrote to
it.<br/>
The filters for input and output delay the signal by 19 samples each, 38 samples
at 44100Hz altogether.<br/>

#### Speed of Sound
The speed of sound is circa 340 meters per second (in dry air, at room
temperature). For example, a voice that travels to a wall at 17 meters
distance, and back to its origin, should have a delay of 0.1 seconds.<br/>

#### Reverb Buffer Resampling
Input and output to/from the reverb unit is resampled using a 39-tap FIR filter
with the following coefficients. <br/>

```
 -0001h,  0000h,  0002h,  0000h, -000Ah,  0000h,  0023h,  0000h,
 -0067h,  0000h,  010Ah,  0000h, -0268h,  0000h,  0534h,  0000h,
 -0B90h,  0000h,  2806h,  4000h,  2806h,  0000h, -0B90h,  0000h,
  0534h,  0000h, -0268h,  0000h,  010Ah,  0000h, -0067h,  0000h,
  0023h,  0000h, -000Ah,  0000h,  0002h,  0000h, -0001h,
```

With c(0..38) being the coefficients, and Sat(x) as in Reverb Precision:<br/>
```
  ___Input, at 44100Hz (Mix is the sum of all voices with reverb enabled)______
  In(n) = Mix(n) saturated to -8000h..+7FFFh
  Lin   = Sat(SUM(In(n-i)*c(i) SAR 14))       ;i=0..38
  ___Output, Lout(m) is the 22050Hz result, two samples for each_______________
  Wet   = Lout(m-9)                           ;center coefficient, 4000h
  Wet   = Sat(SUM(Lout(m-i)*c(i*2) SAR 13))   ;i=0..19, other coefficients
```
Left and right take turns, one of them gets a new Lin and Lout while the other
one is at the center coefficient.<br/>

##   SPU Reverb Examples
#### Reverb Examples
Below are some Reverb examples. Each shows the required memory size and the
Reverb register settings. For the size, set Port 1F801DA2h to
"(80000h-size)/8". The settings are for Port 1F801DC0h..1F801DFFh, arranged like
so:<br/>
```
  dAPF1  dAPF2  vIIR   vCOMB1 vCOMB2  vCOMB3  vCOMB4  vWALL   ;1F801DC0h..CEh
  vAPF1  vAPF2  mLSAME mRSAME mLCOMB1 mRCOMB1 mLCOMB2 mRCOMB2 ;1F801DD0h..DEh
  dLSAME dRSAME mLDIFF mRDIFF mLCOMB3 mRCOMB3 mLCOMB4 mRCOMB4 ;1F801DE0h..EEh
  dLDIFF dRDIFF mLAPF1 mRAPF1 mLAPF2  mRAPF2  vLIN    vRIN    ;1F801DF0h..FEh
```
Also initialize Port 1F801D84h, 1F801D86h, 1F801D98h, and ATTR, and zerofill the
Reverb Buffer, so that no garbage values are output when activating reverb. Port
1F801DACh must be initialized to 0004h, too: with 0000h, 0002h, 000Ch or 000Eh the
address that reverb writes to doesn't move (SCPH-1001, SCPH-5501 and
SCPH-7001).<br/>

The sizes below are the amount of memory the official library allocates for
each preset. The reverb unit itself needs only the largest address register
(mLSAME..mRAPF2, dLSAME..dRDIFF, in 8-byte units) plus one unit. For most
presets that is within a few bytes of the listed size. But Half Echo needs only
1B90h bytes, and Chaos Echo and Delay only 10000h.<br/>
The write pointer sweeps the whole area from 1F801DA2h\*8 to 7FFFFh and wraps
back to the start. Nothing below 1F801DA2h\*8 is written as long as every
address register fits the area, so a smaller area computed this way is safe.
With the listed sizes, the extra space is written but never read back by these
settings.<br/>
When shrinking the area, change the address registers first. Values left over
from a larger preset write below 1F801DA2h\*8 and overwrite sample data there.
The [mLDIFF-2] and [mRDIFF-2] reads of presets with mLDIFF=mRDIFF=0000h come
from below the area whatever its size (see the Reverb Formula notes).<br/>

#### Room (size=26C0h bytes)
```
  007Dh,005Bh,6D80h,54B8h,BED0h,0000h,0000h,BA80h
  5800h,5300h,04D6h,0333h,03F0h,0227h,0374h,01EFh
  0334h,01B5h,0000h,0000h,0000h,0000h,0000h,0000h
  0000h,0000h,01B4h,0136h,00B8h,005Ch,8000h,8000h
```

#### Studio Small (size=1F40h bytes)
```
  0033h,0025h,70F0h,4FA8h,BCE0h,4410h,C0F0h,9C00h
  5280h,4EC0h,03E4h,031Bh,03A4h,02AFh,0372h,0266h
  031Ch,025Dh,025Ch,018Eh,022Fh,0135h,01D2h,00B7h
  018Fh,00B5h,00B4h,0080h,004Ch,0026h,8000h,8000h
```

#### Studio Medium (size=4840h bytes)
```
  00B1h,007Fh,70F0h,4FA8h,BCE0h,4510h,BEF0h,B4C0h
  5280h,4EC0h,0904h,076Bh,0824h,065Fh,07A2h,0616h
  076Ch,05EDh,05ECh,042Eh,050Fh,0305h,0462h,02B7h
  042Fh,0265h,0264h,01B2h,0100h,0080h,8000h,8000h
```

#### Studio Large (size=6FE0h bytes)
```
  00E3h,00A9h,6F60h,4FA8h,BCE0h,4510h,BEF0h,A680h
  5680h,52C0h,0DFBh,0B58h,0D09h,0A3Ch,0BD9h,0973h
  0B59h,08DAh,08D9h,05E9h,07ECh,04B0h,06EFh,03D2h
  05EAh,031Dh,031Ch,0238h,0154h,00AAh,8000h,8000h
```

#### Hall (size=ADE0h bytes)
```
  01A5h,0139h,6000h,5000h,4C00h,B800h,BC00h,C000h
  6000h,5C00h,15BAh,11BBh,14C2h,10BDh,11BCh,0DC1h
  11C0h,0DC3h,0DC0h,09C1h,0BC4h,07C1h,0A00h,06CDh
  09C2h,05C1h,05C0h,041Ah,0274h,013Ah,8000h,8000h
```

#### Half Echo (size=3C00h bytes, minimum 1B90h)
```
  0017h,0013h,70F0h,4FA8h,BCE0h,4510h,BEF0h,8500h
  5F80h,54C0h,0371h,02AFh,02E5h,01DFh,02B0h,01D7h
  0358h,026Ah,01D6h,011Eh,012Dh,00B1h,011Fh,0059h
  01A0h,00E3h,0058h,0040h,0028h,0014h,8000h,8000h
```

#### Space Echo (size=F6C0h bytes)
```
  033Dh,0231h,7E00h,5000h,B400h,B000h,4C00h,B000h
  6000h,5400h,1ED6h,1A31h,1D14h,183Bh,1BC2h,16B2h
  1A32h,15EFh,15EEh,1055h,1334h,0F2Dh,11F6h,0C5Dh
  1056h,0AE1h,0AE0h,07A2h,0464h,0232h,8000h,8000h
```

#### Chaos Echo (almost infinite) (size=18040h bytes, minimum 10000h)
```
  0001h,0001h,7FFFh,7FFFh,0000h,0000h,0000h,8100h
  0000h,0000h,1FFFh,0FFFh,1005h,0005h,0000h,0000h
  1005h,0005h,0000h,0000h,0000h,0000h,0000h,0000h
  0000h,0000h,1004h,1002h,0004h,0002h,8000h,8000h
```

#### Delay (one-shot echo) (size=18040h bytes, minimum 10000h)
```
  0001h,0001h,7FFFh,7FFFh,0000h,0000h,0000h,0000h
  0000h,0000h,1FFFh,0FFFh,1005h,0005h,0000h,0000h
  1005h,0005h,0000h,0000h,0000h,0000h,0000h,0000h
  0000h,0000h,1004h,1002h,0004h,0002h,8000h,8000h
```

#### Reverb off (size=10h dummy bytes)
```
  0000h,0000h,0000h,0000h,0000h,0000h,0000h,0000h
  0000h,0000h,0001h,0001h,0001h,0001h,0001h,0001h
  0000h,0000h,0001h,0001h,0001h,0001h,0001h,0001h
  0000h,0000h,0001h,0001h,0001h,0001h,0000h,0000h
```
Note that the memory offsets should be 0001h here (not 0000h). With 0000h,
[mxSAME-2] and [mxDIFF-2] read from below the work area (see the Reverb
Formula notes). So while reverb master enable is set, a zerofilled work area is
refilled with whatever lies below it. With reverb master enable clear, the
zerofill holds. With it set and 0001h offsets, the zerofill holds on a 40h-byte
area, but with a 10h-byte area an SCPH-9002 kept two halfwords of the old data.
This was measured on SCPH-1001, SCPH-5501, SCPH-7001 and SCPH-9002.<br/>
Also, when not using reverb, Port 1F801D84h, 1F801D86h, 1F801D98h, and the ATTR
reverb bits should be set to zero.<br/>



##   SPU Unknown Registers
#### `0x1f801da0` - unused?
#### `0x1f801dbc` - 4 bytes - unused?
#### `0x1f801e60` - 32 bytes - unused?
1F801E60h..1F801E7Fh keep what is written to them, and hold random values after
power-on. 1F801DA0h returns the written value only at first, and sometimes a changed
one. Some time later, at most about 3000 scanlines, it reads 0. This was measured on
SCPH-1000, SCPH-1001, SCPH-5501 and SCPH-7001.<br/>
The registers are read/write-able. Writing any values to them doesn't seem to
have any effect on sound output, with one exception. On some consoles any write
to 1F801DBCh, including of the value read from it, can stop the capture buffer
of voice 1 from being written. Apart from 1F801DA0h, the SPU doesn't seem to modify the
registers at any time during sound output, reverb calculations, or activated
external audio input. The registers seem to be just some kind of general-purpose
RAM.<br/>

##   SPU Internal State Machine from SPU RAM Timing
### Introduction

The 33.8 Mhz clock of the PSX is a well chosen value.
It is exactly 768 x 44.1 Khz, so there are 768 cycles of system clock for each audio sample in CD quality.
The state machine therefore has to repeat its complete cycle every 768 system clock cycles.

Now the full job to do within those 768 cycles:

- 24 channels to process.
- Reverb to compute and write back.
- Write back to voice 1 / 3, audio CD L/R.
- Do transfer from/to CPU bus of SPU RAM data if asked.

### First look at the data from logic analyzer.

By looking at the signal of the SPU RAM chip, it is possible to figure out what it is reading and writing.

- A read or a write to the SPU RAM takes 8 clock cycles. That probably leaves time for refresh and the like, but this was not checked in detail.
- Each channel uses 24 cycles (3 operations of 8 cycles).
    - Two reads for the current ADPCM block: one of the header of the currently played ADPCM block, one of the current 16 bits of the ADPCM.
    - One unrelated read (see Notes below).
- 8 Cycles for each operation : WRITE CD Left, WRITE CD Right, Voice 1 WRITE, Voice 3 WRITE.
- Reverb operations : 14 memory operations of 8 cycles.

### Sequence of work

The data shows what the operations are, and in what order they are done.
It does not show which operation is the first in the loop.
So we arbitrarily decide to start the loop at 'Voice 1' (voice being from 1 to 24).

- Voice 1
- Write CD Left
- Write CD Right
- Write Voice 1
- Write Voice 3
- Reverb
- Voice 2
- Voice 3
- Voice 4
- ...
- ...
- Voice 23
- Voice 24

As written earlier, each Voice is 3x RAM access (one unrelated), reverb is 14x RAM access, then 4x RAM access for all the writes.


### What we can guess from those information.
- If system wants to keep reverb done in the end, and write in sync against Voice 1 and 3, then the loop would most likely start at Voice 2. STATX and ENDX are refreshed right before Voice 2 as well.
- The ADPCM decoder has to keep internal state about the samples. As the algorithm depends on the previous value inside a block, it can't directly access a given sample in the block.
- We also understand why reverb uses 22 Khz: there is not enough bandwidth to do everything in 768 cycles at 44.1 Khz.
- Even when voices are not active, they always read something. Our guess is that the sample is simply ignored at some point in the data path (volume set to zero internally or mux not selecting the value).
    - If garbage is introduced in those reads, it may be possible to find out how it is cancelled. The way would be to suddenly enable the channel and read the sample out of channel 1 or 3. This relates to the history of samples that the DSP keeps for Gaussian Interpolation.

### Reverb Computation Order
```
             [Left Side]        [Right Side]
READ REVERB   dLSame            dRSame
READ REVERB   mLSame-1          mRSame-1
READ REVERB   dRDiff            dLDiff
XXXX REVERB   mLSame            mRSame          <-- WRITE becomes READ if REVERB DISABLED.
READ REVERB   mLDiff-1          mRDiff-1
READ REVERB   mLComb1           mRComb1
XXXX REVERB   mLDiff            mRDiff          <-- WRITE becomes READ if REVERB DISABLED.
READ REVERB   mLComb2           mRComb2
READ REVERB   mLComb3           mRComb3
READ REVERB   mLComb4           mRComb4
READ REVERB   mLAPF1 - dAPF1    mRAPF1 - dAPF1
READ REVERB   mLAPF2 - dAPF2    mRAPF2 - dAPF2
XXXX REVERB   mLAPF1            mRAPF1          <-- WRITE becomes READ if REVERB DISABLED.
XXXX REVERB   mLAPF2            mRAPF2          <-- WRITE becomes READ if REVERB DISABLED.
```
We anticipate that the easiest way in hardware to disable/enable the REVERB function would be to switch those WRITEs into READs.

### Voices
```
Read Header word in current ADPCM block.
Read Current Sample 16 bit word in current ADPCM block.
Read [UNRELATED ADR ? Not related to current block...]
```

### Notes
- Remaining cycles.
    - With 24x24 + 4x8 + 14x8 = 720 cycles out of 768 cycles.
    - That would mean 6 READ/WRITE should still be possible.
    - They are all between Voice 1 and Voice 2: the SPU interrupts of these two come 216 cycles apart, where 1x Voice, 4x WRITE and Reverb make 168. All other voices follow each other after 24 cycles.
- UNRELATED READ in voices : this fits the transfers from [CPU->SPU RAM] or [SPU RAM->CPU], which move one halfword along with each voice (measured, see Transfer Speed)
    - That would equate to a transfer performance of 24 x 2 byte x 44100 Hz = 2,116,800 bytes/sec
- The fixed READ timing would also explain why the CPU can't directly read SPU RAM, as the SPU needs to be the master to push the data.
    - It only works with DMA waiting for the data to be sent.

Not everything is fully clear yet. The SPU needs proper tests to validate or invalidate various assumptions.
Our findings are based on a logic analyzer log made using the PSX boot sounds. The values of the registers were known thanks to emulators.
