#   Memory Transfer Commands

The high 3 bits select the next three commands: 4 (100), 5 (101), and 6 (110).
For them, the remaining 29 bits are ignored, and can be set to any value.

#### VRAM to VRAM blitting - command 4 (100)
```
  1st  Command
  2nd  Source Coord      (YyyyXxxxh)  ;Xpos counted in halfwords
  3rd  Destination Coord (YyyyXxxxh)  ;Xpos counted in halfwords
  4th  Width+Height      (YsizXsizh)  ;Xsiz counted in halfwords
```
Copies data within framebuffer. The transfer is affected by Mask setting.<br/>
The copy runs row by row from the top, and each row from left to right in pieces
of 128 pixels, each piece read before it is written. A copy whose destination
overlaps its source therefore comes out right when it moves the data up or to
the left. It comes out wrong when it moves the data down, and when it moves the
data right along the same rows and is wider than 128 pixels. Moved down by one row, every destination row
repeats the source's top row. When a copy moves right along the same rows by N
pixels (1 to 128), the first 128 pixels of each row are right. In every later
piece of 128, the first N pixels come from pixels the copy has already
overwritten. So a copy 128 pixels wide or less comes out right. The v0 and v2
GPUs do the same, and the overlap does not change the copy's time (see
[Drawing Timings](drawing-timings.md)).<br/>

#### CPU to VRAM blitting - command 5 (101)
```
  1st  Command
  2nd  Destination Coord (YyyyXxxxh)  ;Xpos counted in halfwords
  3rd  Width+Height      (YsizXsizh)  ;Xsiz counted in halfwords
  ...  Data              (...)      <--- usually transferred via DMA
```
Transfers data from CPU to frame buffer. If the number of halfwords to be sent
is odd, an extra halfword should be sent, as packets consist of 32bit words. The
transfer is affected by Mask setting.<br/>
On v2 GPUs the data is written to VRAM one complete row of the rectangle at a
time. The words of a row that is not finished yet stay inside the GPU until more
GP0 data completes it. Waiting does not flush them, and GP1(00h) throws them
away. So a transfer cut short loses its whole last partial row. GP1(01h) is
different: it writes the held words of the partial row to VRAM before ending the
transfer. The v0 GPU writes the words of a partial row to VRAM as they
arrive.<br/>
When the width is odd, a row can end in the middle of a word. The halfword that
starts the next row is then not written until the following word arrives. If the
transfer is ended there by GP1(01h) or GP1(00h), or left waiting, that pixel stays
unwritten, on v0 and v2 GPUs alike.<br/>
Until the last word has arrived, the GPU takes every GP0 word as image data,
whatever its value: GP0(01h), GP0(02h), GP0(1Fh), GP0(60h) and GP0(E1h, E3h..E6h) words written
then become pixels, and so do the words of a DMA2 linked list sent meanwhile.
While it waits, GPUSTAT bit 26 reads 0 and bit 28 reads 1 (see
[Ready Bits](status-register.md#ready-bits)). GP1(10h) queries and GPUREAD reads
do not end the transfer. GP1(01h) and GP1(00h) do; the next GP0 word is then a
command.<br/>

#### VRAM to CPU blitting - command 6 (110)
```
  1st  Command                       ;\
  2nd  Source Coord      (YyyyXxxxh) ; write to GP0 port (as usual)
  3rd  Width+Height      (YsizXsizh) ;/
  ...  Data              (...)       ;<--- read from GPUREAD (or via DMA)
```
Transfers data from frame buffer to CPU. The parameters go through GP0 like any
other command, but the image data comes back on GPUREAD (1F801810h when read),
not through the GP0 command FIFO. Wait for bit27 of the status register to be
set before reading the image data. Read it in 32bit units: an 8bit or 16bit read
takes a whole word out of the transfer too. When the number of halfwords is odd,
an extra halfword is added at the end, as packets consist of 32bit words. It
holds the VRAM pixel that follows the last pixel of the last row, at X+Xsiz
(wrapping from 1023 to 0) on that row.<br/>
GP0 commands written during the transfer, settings and GP0(1Fh) included, wait
until the data has been read out, then run (within ~100 cycles of the last
GPUREAD word). A GP0(02h) fill over the source area does not change the data
being read; it runs after the read.<br/>

#### Masking and Rounding for FILL Command parameters
```
  Xpos=(Xpos AND 3F0h)                       ;range 0..3F0h, in steps of 10h
  Ypos=(Ypos AND 1FFh)                       ;range 0..1FFh
  Xsiz=((Xsiz AND 3FFh)+0Fh) AND (NOT 0Fh)   ;range 0..400h, in steps of 10h
  Ysiz=((Ysiz AND 1FFh))                     ;range 0..1FFh
```
Fill does NOT occur when Xsiz=0 or Ysiz=0 (unlike for Copy commands).
Xsiz=400h works only indirectly: Param=400h is handled as Xsiz=0, however,
Param=3F1h..3FFh is rounded-up and handled as Xsiz=400h.<br/>

Note that because of the height (Ysiz) masking, a maximum of 511 rows can be
filled in a single command. Calling a fill with a full VRAM height of 512 rows
will be ineffective as the height will be masked to 0.<br/>

On v2 GPUs, a fill that follows another fill directly can come out wrong. In
lists of small fills, sent by DMA or by the CPU, up to about one in a hundred
had its first row left out, and its other rows in the color of the fill before
it or in another wrong color. More rarely, one row had the color of the next
fill. Waiting until the GPU is idle again (GPUSTAT bit 26) before each fill
avoids it, and so does a 1x1 rectangle between two fills. GP0(00h) or GP0(E1h)
in between does not help. It was seen with 16x5 to 16x8, 32x8 and 32x16 pixels,
not with 16x1, 16x2, 16x4, 16x12, 16x16, 16x32, 16x64 or 256x8, and never on the
v0 GPU.<br/>

The 9-bit Ysiz mask is intrinsic to GP0(02h) and applies regardless of the
GP1(09h) state on 2 MB systems. Even with the upper bank enabled, a single
fast-fill can only cover 511 rows at a time; covering the full 1024-row
2 MB VRAM requires two or more fills with appropriate Ypos values. The Ypos
field separately follows the GP1(09h) gating: with bit 0 = 0 it is masked to
9 bits (mirror), with bit 0 = 1 the full 10-bit range is honored. A fill
whose (Ypos + Ysiz) exceeds the addressable VRAM size wraps to the opposite
edge per the Wrapping note below.

#### Masking for COPY Commands parameters
```
  Xpos=(Xpos AND 3FFh)                       ;range 0..3FFh
  Ypos=(Ypos AND 1FFh)                       ;range 0..1FFh
  Xsiz=((Xsiz-1) AND 3FFh)+1                 ;range 1..400h
  Ysiz=((Ysiz-1) AND 1FFh)+1                 ;range 1..200h
```
Parameters are just clipped to 10bit/9bit range, the only special case is that
Size=0 is handled as Size=max. Ysiz is therefore in the range 1..512, and the
formula gives a non-monotone result for raw Ysiz values that have bit 9 set:
e.g. raw Ysiz=513 produces an effective transfer of 1 row, raw Ysiz=520
produces 8 rows, and raw Ysiz=1024 produces 512 rows. Software issuing a
transfer should match the data phase to the effective Ysiz, otherwise the
extra CPU writes will overflow into the GP0 command stream and corrupt the
GPU state.<br/>
Raw Width+Height FFFFFFFFh is no special case either: it is 1023x511, the same
as 01FF03FFh. GP0(A0h) takes 261377 words for it (522753 pixels, the last word's
upper halfword unused), GP0(C0h) returns 261377 words, and GP0(80h) copies the
same rectangle.<br/>

On 2 MB systems, the Ypos 9-bit mask above is the masking that applies with
GP1(09h).0=0; with GP1(09h).0=1 the upper Y bit is also honored and Ypos
covers the full 0..1023 range. The Ysiz mask is unchanged. Source / destination
regions may therefore straddle the Y=512 bank boundary cleanly when GP1(09h)
is enabled, including the case where both the source and the destination of a
GP0(80h) blit are on opposite sides of the boundary.<br/>

#### Notes
The coordinates for the above VRAM transfer commands are absolute framebuffer
addresses (not relative to Draw Offset, and not clipped to Draw Area).<br/>
Transfers work at any time, by DMA too: a 64x64 GP0(A0h) upload sent by DMA2 in
block mode (16-word blocks, GP1(04h)=2) arrives intact with the display enabled,
whether it starts in V-Blank or in the middle of the active display. Blocks of
20h or 40h words can lose halfwords depending on where in a scanline the
transfer starts, see [GPU Versions](versions.md).<br/>

#### Wrapping
If the Source/Dest starting points plus the width/height value exceed the
addressable VRAM size, then the Copy/Fill operations wrap to the opposite
memory edge (without any carry-out from X to Y, nor from Y to X). The
addressable VRAM size is 1024x512 with GP1(09h).0=0, and 1024x1024 on 2 MB
systems with GP1(09h).0=1.<br/>
