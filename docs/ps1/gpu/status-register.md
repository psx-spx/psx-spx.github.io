#   Status Register
####  `0x1f801814`: `GP1` (GPU status register, when read)
nocash's original version of the documentation refers to this register as
`GPUSTAT`; this is not official Sony naming, see
[Legacy names from outdated documentation](../system/iomap.md#legacy-names-from-outdated-documentation)
for other renamed registers.<br/>
```
  0-3   TBX   Texture page X Base   (N*64)                              ;GP0(E1h).0-3
  4     TBY   Texture page Y Base 1 (N*256) (0 or 256, plus bit 15)     ;GP0(E1h).4
  5-6   ABR   Semi-transparency     (0=B/2+F/2, 1=B+F, 2=B-F, 3=B+F/4)  ;GP0(E1h).5-6
  7-8   TPF   Texture page colors   (0=4bit, 1=8bit, 2=15bit, 3=Reserved)GP0(E1h).7-8
  9     DTD   Dither 24bit to 15bit (0=Off/strip LSBs, 1=Dither Enabled);GP0(E1h).9
  10    DFE   Drawing to display area (0=Prohibited, 1=Allowed)         ;GP0(E1h).10
  11    PBW   Set Mask-bit when drawing pixels (0=No, 1=Yes/Mask)       ;GP0(E6h).0
  12    PBC   Draw Pixels           (0=Always, 1=Not to Masked areas)   ;GP0(E6h).1
  13    ODE2  Interlace Field       (v2 GPU only, see below)
  14    REV?  Flip screen horizontally (v1 only; v2 only reads it back) ;GP1(08h).7
  15    TBY2  Texture page Y Base 2 (N*512) (v2 only, if GP1(09h).0=1)  ;GP0(E1h).11
  16    HDS2  Horizontal Resolution 2     (0=256/320/512/640, 1=368)    ;GP1(08h).6
  17-18 HDS   Horizontal Resolution 1     (0=256, 1=320, 2=512, 3=640)  ;GP1(08h).0-1
  19    VDS   Vertical Resolution         (0=240, 1=480, when Bit22=1)  ;GP1(08h).2
  20    NPB   Video Mode                  (0=NTSC/60Hz, 1=PAL/50Hz)     ;GP1(08h).3
  21    LBS   Display Area Color Depth    (0=15bit, 1=24bit)            ;GP1(08h).4
  22    IRS   Vertical Interlace          (0=Off, 1=On)                 ;GP1(08h).5
  23    DMSK  Display Enable              (0=Enabled, 1=Disabled)       ;GP1(03h).0
  24    IRQ   Interrupt Request (IRQ1)    (0=Off, 1=IRQ)       ;GP0(1Fh)/GP1(02h)
  25    DREQ  DMA / Data Request, meaning depends on GP1(04h) DMA Direction:
                When GP1(04h)=0 ---> Always zero (0)
                When GP1(04h)=1 ---> GP0 write FIFO below 9 words (0=No, 1=Yes)
                When GP1(04h)=2 ---> Same as bit 28
                When GP1(04h)=3 ---> Same as bit 27
  26    IDLE  Ready to receive Cmd Word   (0=No, 1=Ready)  ;GP0(...) ;via GP0 write
  27    RFFL  GP0 read data ready         (0=No, 1=Ready)  ;GP0(C0h) ;via GPUREAD
  28    WFEP  Ready for a DMA block/node  (0=No, 1=Ready)  ;GP0(...) ;via GP0 write
  29-30 DMD   DMA Direction, selects the DMA request (0=Off, 1=GP0 FIFO below 9
              words, 2=Bit 28, 3=Bit 27)                                ;GP1(04h).0-1
  31    ODE   LSB of the VRAM row being displayed (see below)
```
Bits 0-8 are also changed by the texpage attribute of a textured polygon, bits 9-10
are not. Bit 11 of that attribute is the second texture page Y bit, so on v2 GPUs with
GP1(09h).0=1 it changes bit 15 here, as GP0(E1h) does.<br/>
Bit 31 is the lowest bit of the VRAM row being scanned out, counting the row
of scanline Y1 as GP1(05h)'s Y. In 240-lines mode that is Y+(scanline-Y1), so
the bit changes per scanline; in 480-lines mode it is Y plus the field, so it
holds for a whole field (see below). Outside the display range (vertical
retrace and upper/lower screen border) it reads Y AND 1: zero for an even Y,
one for an odd Y, which also inverts the 480i pattern below. Y has no effect on
the field lengths or the vblank IRQ.<br/>
The bit names listed here are from version 2.8 of the PS2 SDK, which includes
unstripped debug symbols that reference the PGIF's `PG_STAT` register used for
PS1 GPU emulation; some of them appear in PS1 libraries as well.<br/>

#### Bits 13 and 31 in 480-line interlaced mode
In 480i the fields alternate between a long and a short one: 263 and 262 lines
in NTSC, 313 and 312 in PAL. Counting lines as hblanks since the vblank that
opens each field, with the display range used here (Y1=10h, Y2=100h in NTSC,
Y1=27h, Y2=125h in PAL) and an even GP1(05h) Y:
```
  Bit  GPU    NTSC 263-line field      NTSC 262-line field
  31   v0/v2  0 for lines 0-22,        always 0
              1 from 23 until vblank
  13   v2     1 for lines 0-5, 0 from 6   0 for lines 0-4, 1 from 5
  13   v0     always 0                 always 0

  Bit  GPU    PAL 313-line field       PAL 312-line field
  31   v0/v2  0 for lines 0-58,        always 0
              1 from 59 until vblank
  13   v2     1 for lines 0-18,        0 for lines 0-17, 1 from 18
              0 from 19
  13   v0     always 0                 always 0
```
Neither change is tied to the vblank. Bit 31 goes to 1 on scanline Y1, the top
of the display area, and back to 0 at the vblank. Bit 13 changes on the last
scanline of each frame, the one before scanline 0: it falls at the end of the
long frame and rises at the end of the short one. Moving Y2 moves bit 13's
change relative to the vblank: in NTSC it comes 1 and 2 lines after the vblank
with Y2=104h, 21 and 22 with Y2=F0h. Moving Y1 moves bit 31's change: with
Y1=20h it comes 39 lines after the vblank. A Y2 above 105h in NTSC or 137h in PAL,
the last scanline of the short frame, gives no vblank IRQ at all.<br/>
So on a v2 GPU bit 13 tells the fields apart all the way through the vblank.
On a v0 GPU bit 13 never sets in this mode, which leaves bit 31. Bit 31 behaves
the same on both and, with an even Y, only reads 1 during the displayed lines
of the long field.
The timeline is the same at 256, 320, 368, 512 and 640 pixels wide, in NTSC and in
PAL, and does not depend on GP0(E1h).10 or on the display being enabled.<br/>
With GP0(E1h).10=0, the GPU does not draw the rows of the parity bit 31
indicates: odd rows while it reads 1, even rows while it reads 0. See
[Draw to display enable](misc.md#draw-to-display-enable).<br/>

#### Switching interlace on and off
In this section a frame runs from scanline 0 to the next scanline 0, and a long
frame is the 263-line (313 in PAL) one. Its extra line is at the bottom, after
its vblank, so the long vblank-to-vblank field in the table above holds the
display of a short frame: with an even Y, bit 31 reads 1 during a short frame's
display and 0 during a long frame's.<br/>
The GPU keeps a field flag while interlace is off. The flag is the type of the
frame in which interlace was last turned off. After GP1(00h) it is "long". On a
v2 GPU bit 13 shows it (1=long). On v0 it exists but is not visible.<br/>
When GP1(08h) turns interlace on (240p to 480i), the frame the write falls in
becomes the held type, and the frames alternate from there. It does not matter
which line the write lands on or how many 240p frames came in between. The write
frame does not toggle the flag first: after a held long frame, that frame keeps
bit 31 at 0 and the first display with bit 31 at 1 is in the next frame. The
exception is a write near the end of the frame, in the windows below.<br/>
After interlace is turned off (480i to 240p), every frame is 263 lines (314 in
PAL) from the frame in progress on, and bit 31 toggles per scanline from the
write on. The held flag is the type of the frame interlace was turned off in.
The exception starts at a point inside scanline 311 (261 in NTSC): from there on
the next frame's type has already been chosen and is held instead. That point is
on the same line for both types. In a short frame it is in the first half of the
last line. In a long frame that line is the one before the last.<br/>
Bit 13 keeps the held value in 240p, so it reads 0 or 1 depending on where
interlace was turned off. In 480i it changes on each frame's last line (see
above), which for a long frame is one line after the point that chooses the next
frame. GP1(00h) sets the flag itself to long, not only bit 13: bit 13 reads 1
after it, and the next switch to 480i starts with a long frame on v0 as
well.<br/>
With GP1(08h).5 set but the vertical resolution bit (GP1(08h).2) clear, the
fields keep alternating in length and bit 13 keeps changing per field, but bit
31 toggles per scanline as in 240p.<br/>
The vertical counter is 10 bits wide. Turning interlace on near the end of a
frame can make the counter miss the end of the frame and run on to 1023, about
700 lines with no display, before the held type starts at line 0. These lines have
no vblank IRQ either, unless GP1(07h) is moved there: a Y2 of up to 1023 then raises
IRQ0 at that line (the display was not checked in that case). A write past that
window lets the frame finish as a 240p one (314 or 263
lines), again followed by the held type. Y2 does not move the window, which is
given here to about half a line:
```
  Held type, mode    Overrun from                to
  short, PAL         start of scanline 311       middle of scanline 312
  long,  PAL         middle of scanline 311      start of scanline 313
  short, NTSC        start of scanline 261       middle of scanline 261 (*)
  long,  NTSC        middle of scanline 261      start of scanline 262
```
(\*) Late in scanline 261 when NTSC mode runs from a PAL video clock.<br/>
For example, in PAL, interlace is turned off at scanline 309 and back on at 312.
The next vblank IRQ then comes 1008 lines after the first write, which is
(1024-309)+293 with Y2=125h (293). If the held type is short (bit 13 reads 0), then
bit 31 rises 754 lines after the first write, which is scanline 39 (Y1) after a wrap
at 1024. If it is long, then bit 31 stays 0 for all 1008 lines.<br/>
Bit 31 behaves the same on v0 and v2 in all of these cases, display on and off.
Measured in NTSC on a SCPH-1000 (v0), a SCPH-1001 and a SCPH-5501 (v2), PAL on a
SCPH-1000, a SCPH-5501 and a SCPH-7001; the Y1/Y2 variations on a SCPH-5501, a
SCPH-7001, a SCPH-9002 in NTSC mode and a SCPH-1000.
The held field flag, the overrun window and bit 31 as the row parity were
measured in both modes on a SCPH-1000, a SCPH-3000 and a DTL-H2700 (v0) and a
SCPH-7001 and a SCPH-9002 (v2), the SCPH-9002 and the DTL-H2700 running from a
PAL video clock and the others from an NTSC one.<br/>

#### Note
Further GPU status information can be retrieved via GP1(10h) and GP0(C0h).<br/>

#### Ready Bits
WFEP (bit 28): Reads 0 while words are waiting in the GP0 FIFO, but it is more than a
"FIFO empty" flag. For Polygon and Line Rendering commands, the bit gets cleared
immediately after receiving the command word (ie. before receiving the vertex
parameters). It does not stay cleared while the command draws: bit 28 reads 1
while a triangle, rectangle, fill or copy is still being drawn, and only bit 26
shows the drawing. A triangle sets it again after its setup (a few hundred
cycles at most), a quad once its first triangle is drawn, and a poly-line when
its last segment starts; see the table in
[GP0 write FIFO](i-o-ports-dma-channels-commands-vram.md#gp0-write-fifo). A
poly-line holds it at 0 through its whole stream, under every GP1(04h) setting.
The bit is used as DMA request in DMA Mode 2. Accordingly, the DMA hangs if a
block or linked-list node ends between a polygon or line command word and its
last parameter.<br/>
RFFL (bit 27): Gets set after sending GP0(C0h) and its parameters, and stays set
until all data words are received. It is used as DMA request in DMA Mode 3.
While it is set the GPU runs no GP0 command: words written meanwhile wait in the
FIFO and run once the last GPUREAD word has been read. During that time bit 26
reads 0 and bit 28 reads 1 only while nothing is queued. Bit 25 follows bit 28
with GP1(04h)=2. With GP1(04h)=1 it still means fewer than 9 words counted, and
falls one word earlier than behind a drawing command (at the 9th or 10th word
written). So a DMA2 transfer in that mode keeps sending words during the read.
GP1(01h) clears bit 27 and ends the transfer.<br/>
IDLE (bit 26): Gets set when the GPU wants to receive a command. If the bit is
cleared, then the GPU either wants to receive additional parameters/data, or it
is busy with command execution and doesn't want to receive anything. This bit
can NOT be used alone to determine when the GPU is finished drawing a DMA chain of
primitives: it goes high whenever the GPU runs out of words, for example while the
DMA walks through empty nodes. So wait for the DMA to end first, and then for this
bit. When each node directly follows the last, no pulse was seen between
primitives, reading the bit about every 6 cycles.<br/>
A GP0(A0h) transfer still waiting for image data keeps bit 26 at 0 while bit 28
reads 1, under every GP1(04h) setting, and bit 25 reads 1 with GP1(04h)=1 or 2.
So bit 28 does not mean that an upload is finished. DMA2 in that state keeps
sending words, and the GPU takes them as image data. This holds however long the
GPU waits, for a transfer one word short of a valid size as for a huge one.<br/>
Bit25: This is the DMA Request bit. It is also useful for non-DMA transfers,
especially with GP1(04h)=1. With GP1(04h)=2 it follows bit 28 within a few
cycles: a read can catch bit 28 already set and bit 25 still clear, but not the
other way round.<br/>
