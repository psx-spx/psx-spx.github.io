#   Versions
#### Summary of GPU Differences
```
  Differences...                v0 (160-pin)            v1 (208-pin prototype)  v2 (208-pin)
  GPU Chip                      CXD8514Q                CXD8538Q                CXD8561Q/BQ/CQ/CXD9500Q
  Mainboard                     EARLY-PU-8 and below    Arcade boards only      LATE-PU-8 and up
  Memory Type                   Dual-ported VRAM        Dual-ported VRAM        Normal DRAM
  GP1.R.13 when interlace=off   always 0                unknown                 1 after GP1(00h), else held
  GP1.R.13 in 480i              always 0                unknown                 set during the 262/312-line field
  GP1.R.14                      always 0                screen flip             nonfunctional screen flip
  GP1.R.15                      always 0                always 0?               bit1 of tpage Y base
  GP1(10h:index3..4)            19-bit (1 MB VRAM)      22-bit (2 MB VRAM)      20-bit (2 MB VRAM)
  GP1(10h:index7)               N/A                     00000001h version       00000002h version
  GP1(10h:index8)               mirror of index0        00000000h zero          00000000h zero
  GP1(10h:index9..F)            mirror of index1..7     unknown                 N/A
  GP1(09h)                      N/A                     N/A                     VRAM size
  GP1(20h)                      N/A                     VRAM size/settings      N/A
  GP0(E1h).bit11                N/A                     N/A                     bit1 of tpage Y base
  GP0(E1h).bit12/13             without x/y-flip        without x/y-flip        with x/y-flip
  GP0(03h)                      N/A (not in fifo)       unknown                 unknown/unused command
  Shaded Textures               ((color/8)*texel)/2     unknown                 (color*texel)/16
  GP0(02h) FillVram             xpos.bit0-3=0Fh=bugged  unknown                 xpos.bit0-3=ignored

  dma-to-vram: blksiz=20h and 40h lose halfwords when the transfer starts at
               some points of a scanline, on v0 and v2 alike; 8h, 10h never
  dma-to-vram: v2 GPU in Vblank also takes blksiz=8C0h (320x224 in 17-18
               scanlines), but in 5 of 72 uploads some words (at most 62) were
               wrong. During display, and on the v0 GPU at any time, most of
               the data is lost and the GPU waits for the rest
  dma-to-vram: when the DMA ends, the GPU can still be busy with the last
               words (v0, v2): wait for GPUSTAT.26 before GP1(01h) or
               GP1(00h). With blksiz=1h to 10h and a reset within about 10
               cycles after the DMA, up to 8 of 100 uploads lost words (at
               most 32), and none with the wait. On v2, GP1(01h) lost words
               only with blksiz=10h, not with 1h to 8h.
               GP0(C0h) right after the DMA needs no wait (v0, v2)
   320*224 pix = 11800h pix = 8C00h words
```
The CXD8538Q (v1) GPU was only ever used in some arcade boards. Among other
things, this GPU seems to use completely different drawing commands and has some
additional functionality not available on v0/v2 GPUs. Reportedly GP1(08h).bit7
can be used to flip the screen horizontally, but this is uncertain. The GPU may
however have a smaller texture cache or no cache at all, which would explain why
the screen flipping feature had to be removed from v2 to make room on the die
for the cache.<br/>
There is another arcade-only GPU revision, the CXD8654Q (v2b). It seems to use
the same commands as regular v2 GPUs, but the differences between v2b and v2 are
currently unknown.<br/>

#### Shaded Textures
The v0 GPU crops the 8:8:8 bit color (flat or gouraud) to 5:5:5 bit before multiplying
it with the texture color, resulting in rather poor graphics. For example, the
snow scene in the first level of Tomb Raider I looks a lot smoother on v2 GPUs.
This bug was presumably already fixed on the v1 prototype GPU (unconfirmed).<br/>
The cropped colors look a bit as if dithering were disabled. Technically
dithering works fine, but due to the cropped color input, it always uses the
same dither pattern per 8 intensities, instead of using 8 different dither
patterns.<br/>

#### Memory/Rendering Timings
The v0 GPU uses two Dual-ported VRAM chips. Each has two 16bit databusses, one
for CPU/DMA/rendering access, and one for output to the video DAC. The v2 GPU
uses a normal DRAM chip (with a single 32bit databus).<br/>
On the v0 GPU, the display does not read VRAM pixel by pixel. Each VRAM chip has a buffer
for one row of its memory. Once per scanline, a single cycle on the rendering bus copies a whole
row into that buffer. The chip then shifts it out on the second bus, with a clock of its own.
A row is 512 halfwords in each of the two chips, together one line of VRAM (1024
halfwords). Texels and CLUTs are read on the rendering bus, like everything else that
is drawn.<br/>
The v2 GPU has to read the pixels for the display on the same bus that it draws with. This is why
its drawing gets slower while lines are being displayed.<br/>
Measured drawing and transfer times for both are in
[Drawing Timings](drawing-timings.md).<br/>
The v0 GPU does not slow down on memory accesses performed simultaneously with DAC
output. It also does not slow down on VRAM copies and uploads with an odd X. On the v2
GPU an odd X makes copies of 16 to 32 pixels width up to 8% slower and uploads 1 to 2%.
Wider ones are at most 1% slower, except for 64 pixels wide copies on a SCPH-9002 (4%).<br/>
On the other hand, the v2 GPU's DRAM is faster in some cases, such as
semi-transparent rectangles. During Vblank it is also fast enough for DMA blocks far
larger than the GPU's FIFO, apart from some wrong words in a few uploads.<br/>
DMA uploads in blocks of 20h or 40h words lose halfwords on both the v0 and the
v2 GPU when the transfer starts at certain points of a scanline. These are mostly
within the first 200 or so CPU cycles after the start of a line. On the v2 GPU
they are about 3.5% of start points for 20h-word blocks and 6-7% for 40h-word
blocks. On the v0 GPU they are about 5.7% and 7%. This is with the display on or
off. Blocks of 8h and 10h words never lose any. A program whose uploads always
start at the same point of the frame can avoid them entirely.<br/>

#### X/Y-Flip and PSone 2 MB VRAM
The X/Y-flipping feature may be used by arcade games, provided that the arcade
board is fitted with v2 GPUs. The flipping feature does also work on retail
consoles with v2 GPUs, but PSX games should never use that feature, to maintain
compatibility with older PSX consoles.<br/>
Some PSone consoles are fitted with a 2 MB VRAM chip (K4G163222A, on the -41 and
-51 versions of the PM-41 board, per Sony's service manual), maybe because
smaller chips had not been in production anymore. Only the first 1 MB region is
accessible. However, as all PSone models use a v2 GPU which supports 2 MB VRAM,
it should be possible to rewire the chip selects to make the upper half
accessible.<br/>

#### GPU Detection (and optional VRAM size switching)
Below is a slightly customized GPU Detection function taken from Perfect
Assassin. The index7 latching works ONLY on v1/v2 GPUs, whilst v0 GPUs would
leave the latched value unchanged. As a workaround, the index4 latching is used
to ensure that the latch won't contain 000002h on v0 GPUs. This assumes that
index4 is never set to 000002h.<br/>
```
  [1F801814h]=10000004h       ;GP1(10h).index4 (latch draw area bottom right)
  [1F801814h]=10000007h       ;GP1(10h).index7 (latch GPU version, if any)
  if ([1F801810h] AND 00FFFFFFh)=00000002h then goto @@gpu_v2
  [1F801810h]=([1F801814h] AND 3FFFh) OR E1001000h ;change GP1.read via GP0(E1h)
  dummy=[1F801810h]           ;dummy read (unknown purpose)
  if ([1F801814h] AND 00001000h) then goto @@gpu_v1 else goto @@gpu_v0
 ;---
 @@gpu_v0:
  return 0
 ;---
 @@gpu_v1:
  if want_2mb_vram then [1F801814h]=20000504h  ;GP1(20h)
  return 1
 ;---
 @@gpu_v2:
  if want_2mb_vram then [1F801814h]=09000001h  ;GP1(09h)
  return 2
```
On a v0 GPU the bit tested at the end, GPUSTAT.12, is the mask check bit of
GP0(E6h). The routine returns 1 there if GP0(E6h).1 is set, so clear it first. With
index4 set to 000002h it returns 2 on a v0 GPU.<br/>

#### GP0(02h) FillVram
The FillVram command normally ignores the lower 4bit of the x-coordinate.
Software should always set those bits to zero. If the 4bits are all set, then the
old v0 GPU writes each 2nd pixel to the wrong memory address: the pixels in even
columns land 16 pixels too far to the right. The same happens at any X whose lower 4
bits are all set.
For example, a 32x4 pixel fill produces the following results for x=0..1Fh:<br/>
```
  0h              10h             20h             30h             40h
  |               |               |               |               |
  ################################                                 ;\x=00h..0Eh
  ################################                                 ; and, x=0Fh
  ################################                                 ; on v2 GPU
  ################################                                 ;/
   # # # # # # # ################## # # # # # # #                  ;\
   # # # # # # # ################## # # # # # # #                  ; x=0Fh
   # # # # # # # ################## # # # # # # #                  ; on v0 GPU
   # # # # # # # ################## # # # # # # #                  ;/
                  ################################                 ;\x=10h..1Eh
                  ################################                 ; and, x=1Fh
                  ################################                 ; on v2 GPU
                  ################################                 ;/
                   # # # # # # # ################## # # # # # # #  ;\
                   # # # # # # # ################## # # # # # # #  ; x=1Fh
                   # # # # # # # ################## # # # # # # #  ; on v0 GPU
                   # # # # # # # ################## # # # # # # #  ;/
```
