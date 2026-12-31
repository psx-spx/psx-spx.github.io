#   Display Control Commands (GP1)
GP1 Display Control Commands are sent by writing the 8bit Command number
(MSBs), and 24bit parameter (LSBs) to Port 1F801814h. Unlike GP0 commands, GP1
commands are passed directly to the GPU (ie. they can be sent even when the
FIFO is full). GP1(03h), GP1(08h) and GP1(10h) were seen to take effect at once, while
the GPU is still drawing, and the GP0 commands in the FIFO are still carried out
afterwards. GP1(00h) and GP1(01h) clear the FIFO and stop the command being
drawn, see [GP1(01h)](#gp101h-reset-command-buffer).<br/>

#### GP1(00h) - Reset GPU
```
  0-23  Not used (zero)
```
Resets the GPU to the following values:<br/>
```
  GP1(01h)      ;clear fifo
  GP1(02h)      ;ack irq (0)
  GP1(03h)      ;display off (1)
  GP1(04h)      ;dma off (0)
  GP1(05h)      ;display address (0)
  GP1(06h)      ;display x1,x2 (x1=200h, x2=200h+256*10)
  GP1(07h)      ;display y1,y2 (y1=010h, y2=010h+240)
  GP1(08h)      ;display mode 256x240 NTSC (0)
  GP0(E1h..E6h) ;rendering attributes (0)
```
Accordingly, GP1.read becomes 14802000h (14800000h on the v0 GPU, whose bit 13
reads 0). A read directly after the reset command can still return the old value.
The x1,y1 values are too small, ie. the upper-left edge isn't visible.
Note that GP1(09h) is NOT affected by the reset command.<br/>
The reset also restarts the video timing. The scan goes to the line before line
0, so the next VBlank IRQ0 comes Y2+1 lines after the write (257 lines with the
reset's Y2=100h) wherever in the frame it was written, and the frame continues
normally from there (263 lines in NTSC). Written during the active display, the
reset raises IRQ0 at once (latched within 50 CPU cycles of the write); written
during VBlank, it raises none. GPUSTAT.31 reads 0 after the reset and starts
toggling again 18 lines after the write. Measured in NTSC 240p with the display
off, 5 reps at 27 phases across the frame, identical on a SCPH-1000 (v0 GPU), a DTL-H2700, and a
SCPH-1001, two SCPH-5501, a SCPH-7001 and a SCPH-9002 (v2 GPU).<br/>
The reset selects NTSC timing on a PAL console too: from the first VBlank IRQ0
after it GP1.read.20 is 0 and the frames are 263 lines, run from the console's
PAL video clock, until GP1(08h).3 selects PAL again. The first IRQ0 still comes
257 lines after the write when the reset is written in PAL mode. The reset also
sets the interlace field flag to the long frame, see
[Switching interlace on and off](status-register.md#switching-interlace-on-and-off).<br/>
Because the reset includes GP1(04h)=0, a DMA2 transfer still running stays
stalled after it: CHCR bit 24 stays set and nothing times out (no change in 3
seconds), even though GPUSTAT bit 28 reads 1. It carries on once GP1(04h)
selects a DMA direction again.<br/>
GP1(00h) flushes the texture cache and the CLUT cache, unlike GP1(01h).<br/>
GP1(00h) stops a command that is being drawn, and can lose the last words of a DMA
upload that has just ended, so wait for GPUSTAT.26 first, as for GP1(01h).<br/>

#### GP1(01h) - Reset Command Buffer
```
  0-23  Not used (zero)
```
Resets the command buffer. It flushes neither the texture cache nor the CLUT
cache, use [GP0(01h)](i-o-ports-dma-channels-commands-vram.md#clear-cache) for
that.<br/>
This also drops a command still waiting for its parameters, and the DMA request
comes back at once, so a DMA2 transfer that is still enabled carries on, its
next words taken as new commands. A linked list stopped inside a command
resumes from D2_MADR this way; with D2_CHCR cleared first it stays stopped.
GP1(01h) also ends a pending VRAM-to-CPU transfer; GPUREAD then keeps returning
the word it last held.<br/>
It ends a pending CPU-to-VRAM transfer as well, and the next GP0 word is a command
again. The pixels already sent stay in VRAM: on the v2 GPU, which holds the words
of an unfinished row, GP1(01h) writes them out, where GP1(00h) discards them (see
[CPU to VRAM blitting](memory-transfer-commands.md#cpu-to-vram-blitting-command-5-101)).
Words still in the FIFO are lost. This can hit the last words of a DMA upload that
has just ended (seen on v0 and v2 GPUs, see
[Versions](versions.md#summary-of-gpu-differences)), so wait for GPUSTAT.26 before
GP1(01h).<br/>
A command that has all its parameters and is being drawn is cut short too, by
GP1(01h) and GP1(00h) alike. The drawing stops within about 50 CPU cycles of the
write, also in the middle of a row. The pixels drawn so far stay in VRAM and the
rest are never drawn; a quad stopped in its first triangle doesn't get its second
one. This was seen with GP0(02h) fills, GP0(80h) copies, lines and untextured
rectangles and polygons. For example, with GP0(E1h).10=1, a 640x480 fill stopped
about 1100 cycles after its start has 22 to 24 rows. GP0 commands sent after the reset are
carried out as usual.<br/>
The first GPUSTAT read after the write can still show bit 26 as 0. From then on the
GPU versions differ:<br/>

- v0: bit 26 is 1 from the second read on, within 30 cycles of the write.
- v2, GP1(00h): the same. The drawing ends a little earlier than with GP1(01h), by up
  to about 500 pixels in a fill and 100 in other commands. These are probably pixels
  the GPU still holds and discards, as in an upload.
- v2, GP1(01h): bit 26 takes up to about 170 cycles.

A linked list still running behind the command carries on after GP1(01h): the words
already in the FIFO are lost, and the next node is fetched as usual. To stop it as
well, clear D2_CHCR first. With D2_CHCR=401h, GP1(04h)=0, GP1(02h) and GP1(01h)
written in this order during a fill, the fill is cut short and none of the nodes behind
it are drawn. So to keep the last frame complete, wait for the end of the DMA and then
for GPUSTAT.26 before such a reset.<br/>

#### GP1(02h) - Acknowledge GPU Interrupt (IRQ1)
```
  0-23  Not used (zero)                                        ;GP1.R.24
```
Resets the IRQ flag in GP1.R.IRQ. The flag can be set via GP0(1Fh).<br/>

#### GP1(03h) - Display Enable
```
  0    DMSK  Display On/Off   (0=On, 1=Off)                         ;GP1.R.23
  1-23       Not used (zero)
```
Turns display on/off. "Note that a turned off screen still gives the flicker of
NTSC on a PAL screen if NTSC mode is selected."<br/>
The "Off" setting displays a black picture (and still sends /SYNC signals to
the television set). VBlank IRQ0 keeps coming every frame with the display off.<br/>

#### GP1(04h) - DMA Direction / Data Request
```
  0-1  DMD  DMA Direction                                 ;GP1.R.29-30
              0 ---> No request (off)
              1 ---> Request while less than 9 words are counted in the GP0 FIFO
              2 ---> Request while the GPU can take a block or node (GPUSTAT.28)
              3 ---> Request while VRAM data is ready to be read (GPUSTAT.27)
  2-23      Not used (zero)
```
![The two GPU ports, the FIFO and the DMA request](diagrams/gpu-ports.svg)

The DMA controller is part of the CPU chip. The GPU only sees reads and writes on
its two ports, and doesn't treat words from the DMA and from the CPU differently:
everything written to GP0 goes through the same FIFO, in every mode. GP1 goes past the
FIFO. What the GPU gives back to the DMA controller is one signal, the request (DREQ;
the DMA controller answers on DACK).
This command only selects what the GPU shows on that signal, and GPUSTAT bit 25 reads the
same. It doesn't open, close or redirect anything: the CPU can always write to GP0 and
read GPUREAD, whatever is set here.<br/>
DMA2 looks at the request before each block (SyncMode 1) or each list node (SyncMode
2). The words of one block or node are then sent without looking at it again.<br/>
```
  Mode  Use                  Limits
  1     blocks to GP0        blocks of up to 8 words arrive intact. Larger blocks
                             can lose words, as up to 8 words can be counted already
                             when the block starts, and the FIFO holds 16
  2     blocks to GP0,       blocks of 16 words are fine. The request drops at the
        linked lists         command word of a polygon or line until its last word is
                             in, so a block or node must not end inside one
  3     GPUREAD to RAM       after GP0(C0h) and its parameters
```
See [GP0 write FIFO](i-o-ports-dma-channels-commands-vram.md#gp0-write-fifo) for
details on modes 1 and 2.<br/>

#### Display start/end
Specifies where the display area is positioned on the screen, and how much data
gets sent to the screen. The screen sizes of the display area are valid only if
the horizontal/vertical start/end values are default. By changing these you can
get bigger/smaller display screens. On most TVs there is some black around the
edge, which can be utilised by setting the start of the screen earlier and the
end later. The size of the pixels is NOT changed with these settings, the GPU
simply sends more data to the screen. Some monitors/TVs have a smaller display
area and the extended size might not be visible on those sets. "(Mine is
capable of about 330 pixels horizontal, and 272 vertical in 320\*240 mode)"<br/>

#### GP1(05h) - Start of Display area (in VRAM)
```
  0-9   X (0-1023)    (halfword address in VRAM)  (relative to beginning of VRAM)
  10-18 Y (0-511)     ;\on v0 GPU, or with GP1(09h).0=0
  19-23 Not used (zero)         ;/
  10-19 Y (0-1023)    ;\on v2 GPU with 2 MB VRAM and GP1(09h).0=1
  20-23 Not used (zero)         ;/
```
Upper/left Display source address in VRAM. The size and target position on
screen is set via Display Range registers; target=X1,Y1;
size=((X2-X1)/cycles\_per\_pix), (Y2-Y1).<br/>
On v2 GPUs with 2 MB VRAM enabled via GP1(09h).0=1, the Y field is 10-bit
and the full 0..1023 range is honored. If the displayed area would extend
past Y=1023 the read address wraps modulo 1024, so a display starting at
Y=1023 shows row 1023 followed by row 0 onwards rather than a black
scanline.<br/>

#### GP1(06h) - Horizontal Display range (on Screen)
```
  0-11   X1 (260h+0)       ;12bit       ;\counted in video clock units,
  12-23  X2 (260h+320*8)   ;12bit       ;/relative to HSYNC
```
The figures shown (260h+0 and 260h+320\*8) are typical values programmed by games, not the reset value: 260h is the first visible pixel on normal TV sets, and 320\*8 is a 320-pixel line at 8 video clocks per pixel. After GP1(00h) the registers instead hold X1=200h and X2=200h+256\*10 (a 256-pixel line at 10 clocks per pixel); see the Dotclocks list in [horizontal timings](timings.md#horizontal-timings) for the clocks-per-pixel values.<br/>
Specifies the horizontal range within which the display area is displayed. For
resolutions other than 320 pixels it may be necessary to fine adjust the value
to obtain an exact match (eg. X2=X1+pixels\*cycles\_per\_pix).<br/>
The number of displayed pixels per line is "(((X2-X1)/cycles\_per\_pix)+2) AND
NOT 3", ie. the hardware rounds the width up/down to a multiple of 4 pixels.
The division is rounded up: at 7 clocks per pixel, X2-X1=2555 shows 364 pixels
and 2556 shows 368. This was seen on one SCPH-1001. The rounding of the division
is not measured at other clocks per pixel.<br/>
Most games are using a width equal to the horizontal resolution (ie. 256, 320,
368, 512, 640 pixels). A few games are using slightly smaller widths (probably
due to programming bugs). The PAL version of Pandemonium 2 is using a bigger
"overscan" width of 348 pixels, with X1=1F4h and X2=CDAh
(ensuring an intact picture without borders even on mis-calibrated TV sets).<br/>
The 260h value is the first visible pixel on normal TV Sets. This value is used
by most NTSC games, and some PAL games according to nocash. See the notes on
Mis-Centered PAL games below. The table below, also from official games, has
other values.<br/>
Video clock unit used depends on console region, regardless of NTSC/PAL video
mode set by GP1(08h).3; see section on [nominal video clocks](timings.md#nominal-video-clock)
for values.<br/>

For official games, X1 and X2 depend on the version of Sony's graphics library.
PutDispEnv takes x and w from the screen field of its DISPENV structure. The versions
of 1996/12 and 1997/09 (sys.c 1.129 and 1.135) set X1=260h+x\*10 at every resolution,
and X2=X1+w\*10 (or X2=X1+A00h if w=0).<br/>
The version of 1998/01 (sys.c 1.140) picks X1 and X2 from the table below, by the video
mode and the width of the disp field. It then moves both by x pixels, and multiplies
the range by w/256 (unless w=0). X1 is limited to 1F4h..CB2h in NTSC and 21Ch..C94h in
PAL (1F4h..CDAh in both older versions).<br/>
The table has the values for the fullscreen range:

| Width    | X1  | X2   | Range |
| -------: | :-- | :--- | :---- |
| NTSC 256 | 590 | 3150 | 2560  |
| NTSC 320 | 600 | 3160 | 2560  |
| NTSC 368 | 539 | 3227 | 2688  |
| NTSC 512 | 615 | 3175 | 2560  |
| NTSC 640 | 620 | 3180 | 2560  |
| PAL 256  | 610 | 3170 | 2560  |
| PAL 320  | 624 | 3184 | 2560  |
| PAL 368  | 560 | 3248 | 2688  |
| PAL 512  | 635 | 3195 | 2560  |
| PAL 640  | 640 | 3200 | 2560  |

The 368 rows are 2688 clocks wide, which is 384 pixels at 7 clocks per pixel;
the other rows match their width.<br/>

#### GP1(07h) - Vertical Display range (on Screen)
```
  0-9   Y1 (NTSC=88h-(240/2), PAL=A3h-(288/2))   ;\scanline numbers on screen,
  10-19 Y2 (NTSC=88h+(240/2), PAL=A3h+(288/2))   ;/relative to VSYNC
  20-23 Not used (zero)
```
Specifies the vertical range within which the display area is displayed. The
number of lines is Y2-Y1. Unlike for the width, there's no rounding applied to
the height. IRQ0 comes for Y2 up to 106h in NTSC and 139h in PAL, the last scanline
of the frame. With interlace on (GP1(08h).5, seen in 480i) the limit is the last
scanline of the short frame, 105h in NTSC and 137h in PAL. With a higher Y2 there is
no vblank interrupt (IRQ0) at all, not even in the long frames. The exception is the
overrun described in
[Switching interlace on and off](status-register.md#switching-interlace-on-and-off).
Y1=Y2 gives no vblank interrupts either (seen on v2 GPUs), nor does a Y1 past the end
of the frame. All 10 bits of Y1 and Y2 count: 10h..300h gives no IRQ0, unlike
10h..100h.<br/>
VBlank starts when the scan reaches the line Y2 and ends when it reaches Y1; the
current line is not compared against the range. So a mid-frame GP1(07h) write
never raises IRQ0 by itself:<br/>
```
  Y2 moved above the current line, in the display  IRQ0 at the new Y2, next frame
  Y2 moved below the current line, in the display  IRQ0 at the new Y2, this frame
  Y2 moved below the current line, in VBlank       no IRQ0 this frame
  Y1 moved below the current line, in the display  display runs to Y2 this frame,
                                                   starts at the new Y1 next frame
  Y1 moved above the current line, in VBlank       VBlank lasts the rest of the
                                                   frame, which has no IRQ0
```
"Above" means an earlier line. Rewriting PAL's range from 27..267 to 43..283
11 lines into VBlank and back 4 lines later (Hyper Tennis - Final Match
does this) gives no extra IRQ0. Measured in NTSC and PAL with the display off,
5 reps per case, identical on a SCPH-1000 (v0 GPU), a DTL-H2700, and SCPH-5501,
SCPH-7001 and SCPH-9002 (v2 GPU); the SCPH-1001 matched in NTSC.<br/>
The 88h/A3h values are the middle-scanlines on normal TV Sets. These values are
used by most NTSC games, and some PAL games. See the notes on Mis-Centered PAL
games below.<br/>
The 240/288 values are for fullscreen pictures. Many NTSC games display 240
lines, but on most analog television sets, only 224 lines are visible (8 lines
of overscan on top and 8 lines of overscan on bottom). Many PAL games display
only 240 or 256 lines (underscan with black borders).<br/>
Some games such as Chrono Cross will occasionally adjust these values to create
a screen shake effect, so proper emulation of this command is necessary for
those particular cases. Chrono Cross can also shift the GP1(06h) range in the same
effect. It uses a separate random offset for each direction.<br/>

#### GP1(08h) - Display mode
```
  0-1  HDS   Horizontal Resolution 1     (0=256, 1=320, 2=512, 3=640) ;GP1.R.17-18
  2    VDS   Vertical Resolution         (0=240, 1=480, when Bit5=1)  ;GP1.R.19
  3    NPB   Video Mode                  (0=NTSC/60Hz, 1=PAL/50Hz)    ;GP1.R.20
  4    LBS   Display Area Color Depth    (0=15bit, 1=24bit)           ;GP1.R.21
  5    IRS   Vertical Interlace          (0=Off, 1=On)                ;GP1.R.22
  6    HDS2  Horizontal Resolution 2     (0=256/320/512/640, 1=368)   ;GP1.R.16
  7    REV?  Flip screen horizontally    (0=Off, 1=On, v1 only)       ;GP1.R.14
  8-23       Not used (zero)
```
Without bit 5, bit 2 sets GPUSTAT.19 but does not change the timing: the frames are 263
lines long and GPUSTAT.31 toggles per line, as in 240-line mode (measured in NTSC).<br/>
Note: Interlace must be enabled to see all lines in 480-lines mode. Interlace
causes ugly flickering, so a non-interlaced low resolution image typically has
better quality than a high resolution interlaced image. The intro screens shown
by the BIOS are a pretty bad example. The Display Area Color Depth bit does
NOT affect GP0 draw commands, which always draw in 15 bit. However, the
Vertical Interlace flag DOES affect GP0 draw commands in 480-line mode, see
[Draw to display enable](misc.md#draw-to-display-enable).<br/>
The dot clock is the video clock divided by 10, 8, 5 or 4 for bits 0-1 = 0, 1, 2
or 3. With bit 6 set, it is the video clock divided by 7, whatever bits 0-1 are.<br/>
Bit 7 is referred to as "reverse" by older versions of Sony's GPU library and is
only supported on v1 arcade/prototype GPUs; the only game currently known to use
it is Crypt Killer (Konami GQ). On a v2 GPU setting this bit seems to do
nothing, though nocash's original notes report that it corrupts the display
output instead (possibly on a different sub-revision of the v2 GPU).<br/>

#### GP1(10h) - Read GPU internal register
#### GP1(11h..1Fh) - Mirrors of GP1(10h), Read GPU internal register
After sending the command, the result can be read immediately from the GP0
register. No NOP or other delay is required. GP1.R.RFFL is used only for VRAM
reads, but NOT for register reads, so do not try to wait for that flag.<br/>
The query and the GPUREAD read work during an unfinished GP0(A0h) transfer too,
and do not end it: the GPU still takes the next GP0 words as image data.<br/>
GP1(50h), GP1(90h) and GP1(D0h) act as GP1(10h) as well, while GP1(30h) does
nothing (see GP1(40h..FFh)). GP1(11h..1Fh) behave exactly like GP1(10h). Only the low
bits of the index are decoded: 4 bits on v2, 3 bits on v0.<br/>
```
  0-23  Register index (via following GP0 read)
```
On v0 GPUs, the following indices are supported:<br/>
```
  00h-01h = Returns Nothing (old value in GP0.read remains unchanged)
  02h     = Read Texture Window setting  ;GP0(E2h) ;20bit/MSBs=Nothing
  03h     = Read Draw area top left      ;GP0(E3h) ;19bit/MSBs=Nothing
  04h     = Read Draw area bottom right  ;GP0(E4h) ;19bit/MSBs=Nothing
  05h     = Read Draw offset             ;GP0(E5h) ;22bit
  06h-07h = Returns Nothing (old value in GP0.read remains unchanged)
  08h-FFFFFFh = Mirrors of 00h..07h
```
On v0, "MSBs=Nothing" means the upper bits keep the previous GP0.read value:
reading index 03h (E3h=014A3h) right after index 02h returned ABCDEh gives
814A3h. On v2 the same sequence gives 014A3h, because v2 returns 20 bits for
indices 03h and 04h; its bits 20-31 keep the previous value in the same way, but
read 0 after GP1(00h).<br/>
On v2 GPUs, the following indices are supported (v1 may differ, see
[GPU Versions](versions.md)):<br/>
```
  00h-01h = Returns Nothing (old value in GP0.read remains unchanged)
  02h     = Read Texture Window setting  ;GP0(E2h) ;20bit/MSBs=Nothing
  03h     = Read Draw area top left      ;GP0(E3h) ;20bit/MSBs=Nothing
  04h     = Read Draw area bottom right  ;GP0(E4h) ;20bit/MSBs=Nothing
  05h     = Read Draw offset             ;GP0(E5h) ;22bit
  06h     = Returns Nothing (old value in GP0.read remains unchanged)
  07h     = Read GPU version (1 or 2)
  08h     = Unknown (Returns 00000000h, also with GP1(09h).0=1) (lightgun?)
  09h-0Fh = Returns Nothing (old value in GP0.read remains unchanged)
  10h-FFFFFFh = Mirrors of 00h..0Fh
```
The selected data is latched in GP0. The latched value can be read multiple
times, but the latch isn't automatically updated when changing GP0 registers: after a
new GP0(E2h..E5h) value, send GP1(10h) again.<br/>

#### GP1(09h) - Set VRAM size (v2)
```
  0     Allow Y coordinates in 512-1023 range (0=No/wrap to 0-511, 1=Yes)
  1-23  Not used (no effect on VRAM transfers, GPUSTAT and GP1(10h) index 8)
```
Gates whether the upper Y address bit reaches the VRAM address decoder. With
bit 0 = 0 all Y addressing is masked to
9 bits, so Y=512..1023 aliases Y=0..511 and the upper half of VRAM reads back
as a mirror of the lower half. This is also the case on 1 MB retail consoles.
With bit 0 = 1 the full 10-bit Y range is honored: GP0(E1h).bit11
can reference textures in the second half of VRAM, drawing area / drawing
offset / display area registers all accept Y values in 0..1023, and the
Copy / Fill commands address Y across the full bank. The GPU has two
separate chip select outputs for the first and second half; on a retail
console only the first output is used, so on a 1 MB system with this feature
enabled, a texture page with GP0(E1h).bit11 set has no memory behind it. Every texel
then reads as all ones: FFFFh (opaque white) at 15bpp, CLUT entry 255 at 8bpp and
CLUT entry 15 at 4bpp. If that CLUT entry is 0000h, the texture disappears.
On a 1 MB v2 console with bit 0 = 1, VRAM transfers to Y=512..1023 are
dropped and reads from there return FFFFh, while the lower half keeps its
contents.<br/>
GP1(00h) does not clear bit 0, so software that needs 1 MB addressing has to
write GP1(09h)=0 itself (seen on an SCPH-5501).<br/>
On a DTL-H2700 the upper half mirrored the lower half with either value of
bit 0, and also after GP1(20h) with 501h or 504h. That board's GPU does not
answer GP1(10h) index 7, so it is not a v2 GPU; whether its second VRAM half
is populated is unknown.<br/>
GP1(09h) is supported only on v2 GPUs; v0 GPUs don't support 2 MB VRAM at all
and v1 seems to use command GP1(20h) instead.<br/>

#### GP1(20h) - Set VRAM size (v1)
```
  0-23  Unknown (501h=1 MB, 504h=2 MB, or so?)
```
Seems to be used only on v1 arcade/prototype GPUs. Regular v2 GPUs use GP1(09h)
instead of GP1(20h); on a v2 GPU, GP1(20h) with 501h or 504h has no visible
effect on VRAM transfer addressing, and neither has it on a v0 GPU.<br/>

#### GP1(0Bh) - Unknown/Internal?
```
  0-10  Unknown (GPU crashes after a while when set to 274h..7FFh)
  11-23 Unknown (seems to have no effect)
```
The register doesn't seem to be used by any games.<br/>

#### GP1(0Ah,0Ch..0Fh,21h..3Fh) - N/A
Possibly not used. GP1(0Ah), GP1(0Ch), GP1(0Fh), GP1(21h) and GP1(3Fh) with
parameter 0 change nothing in GPUSTAT, GP0.read or the GP0(E2h..E5h) state.<br/>

#### GP1(40h..FFh) - N/A
These are not mirrors of GP1(00h..3Fh): bits 30-31 of the command are decoded.
GP1(40h), GP1(80h) and GP1(C0h) with the parameters of GP1(00h), GP1(03h),
GP1(04h) and GP1(08h) change nothing in GPUSTAT, GP0.read or the GP0(E2h..E5h)
state. In particular GP1(80000000h) is not a reset: it raises no IRQ0 and
leaves the display on. GP1(23h), GP1(24h) and GP1(28h) likewise do nothing.<br/>
The exception is GP1(10h): GP1(50h), GP1(90h) and GP1(D0h) read the internal
register like GP1(10h), so that command ignores bits 30-31, but not bit 29
(GP1(30h) does nothing). The same on v0 and v2 GPUs.<br/>

#### Mis-Centered PAL Games (wrong GP1(06h)/GP1(07h) settings)
NTSC games are typically well centered (using X1=260h, and Y1/Y2=88h+/-N).<br/>
PAL games should be centered as X1=260h, and Y1/Y2=A3h+/-N. These values would
look good on a Philips Philetta TV Set, and also match up with other common
picture positions (eg. as used by Nintendo's SNES console).<br/>
However, most PAL games use completely different "random" centering values.
Maybe this is caused by different developers trying to match the centering to
the different TV Sets. It looks more as if the PAL developers followed no
system, though: many PAL games even use different centerings for their Intro,
Movie, and actual Game sequences.<br/>
As a result, most PAL games look bad when playing them on a real PSX. For PSX
emulators it may be recommended to ignore the GP1(06h)/GP1(07h) centering, and
instead apply auto-centering to PAL games.<br/>
For PAL game developers, it may be recommended to add a screen centering option
(as found in Tomb Raider 3, for example). It is unknown if this is really
required, or if X1=260h, and Y1/Y2=A3h+/-N would work fine on most or all PAL TV
Sets.<br/>
