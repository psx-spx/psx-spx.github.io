#   Drawing Timings
The time the GPU takes to draw a primitive or run a transfer, for the v0 GPU
(160-pin CXD8514Q, dual-ported VRAM) and the v2 GPU (208-pin CXD8561Q and
later, DRAM). See [GPU Versions](versions.md) for which consoles carry which.<br/>

All figures are in CPU cycles (33.8688 MHz), counted from the last word of the
command until GPUSTAT bits 26 and 28 both read 1. Bit 28 alone rises much
earlier (see [GP0 write FIFO](i-o-ports-dma-channels-commands-vram.md#gp0-write-fifo)),
so bit 26 is what marks the end. A quad's first triangle takes as long as the
same triangle drawn on its own. The cost of the CPU writing
the command words is not included. A primitive costs:<br/>
```
  time = setup + rows * per_row + pixels * per_pixel
```
where rows and pixels are the rows and pixels actually drawn.<br/>
The figures were fitted on primitives of about 4000 to 15000 pixels. Squares of 1x1
to 240x240 pixels were then compared with them. At 64x64 everything is within 12%, and
from 96x96 on within 7%, mostly within 1% on the v0 GPU and 3% on the v2 GPU. Smaller
triangles, rectangles and flat quads are within about 90 cycles, except that uncached
ones of 32x32 are up to 7% faster on the v2 GPU. Untextured and cached ones take at
least 85 to 90 cycles. Gouraud and textured quads take less than the formula gives: up
to a third less at 4x4 to 16x16, and up to 20% less at 32x32. For example, a 16x16 gouraud
quad with an uncached 4bpp texture takes 840 cycles on the v0 GPU and 750 on the v2
GPU, not 1150 and 1050. Both GPUs.<br/>

#### v0 GPU (SCPH-1000)
```
  Primitive                             Setup  Per row  Per pixel
  Triangle, flat                           50        6       0.51
  Triangle, flat, semi                     50        6       1.53
  Triangle, gouraud                       200        6       1.02
  Triangle, gouraud, semi                 200        6       3.06
  Triangle, textured, cached              130        6       1.02
  Triangle, textured, cached, semi        130        6       3.06
  Triangle, textured gouraud, cached      295        6       1.02
  Triangle, textured 4bpp, uncached       170        7       1.85
  Triangle, textured 8bpp, uncached       380        7       2.67
  Triangle, textured 15bpp, uncached      130        6       4.33
  Triangle, tex 15bpp, uncached, semi     130        6       6.36
  Triangle, tex 4bpp, uncached, semi      170        7       3.88
  Triangle, tex 8bpp, uncached, semi      380        7       4.71
  Triangle, tex gouraud, cached, semi     295        6       3.06
  Triangle, tex gouraud 4bpp, uncached    295        7       1.85
  Triangle, tex gouraud 15bpp, uncached   295        6       4.33
  Quad, flat                               50       12       0.51
  Quad, flat, semi                         50       13       1.53
  Quad, gouraud                           335       12       1.02
  Quad, gouraud, semi                     335       12       3.06
  Quad, textured, cached                  215       12       1.02
  Quad, textured, cached, semi            215       12       3.06
  Quad, textured gouraud, cached          490       12       1.02
  Quad, textured 4bpp, uncached           220       13       1.86
  Quad, textured 8bpp, uncached           460       13       2.68
  Quad, textured 15bpp, uncached          215       11       4.33
  Quad, tex 15bpp, uncached, semi         215       11       6.37
  Quad, tex 4bpp, uncached, semi          220       13       3.90
  Quad, tex 8bpp, uncached, semi          460       13       4.72
  Quad, tex gouraud, cached, semi         490       12       3.06
  Quad, tex gouraud 4bpp, uncached        470       13       1.86
  Quad, tex gouraud 15bpp, uncached       470       11       4.34
  Rectangle, flat                          50        6       0.51
  Rectangle, flat, semi                    50        6       1.53
  Rectangle, textured, cached              50        6       0.51
  Rectangle, textured, cached, semi        50        6       1.53
  Rectangle, textured 4bpp, uncached       50        0       1.36
  Rectangle, textured 8bpp, uncached      300        1       2.16
  Rectangle, textured 15bpp, uncached      50        1       3.81
  Rectangle, tex 4bpp, uncached, semi      50        0       2.38
  Rectangle, tex 8bpp, uncached, semi     300        1       3.18
  Rectangle, tex 15bpp, uncached, semi     50        1       4.84
```
```
  Line (single segment)                 Setup            Per pixel
  Line, horizontal                         60                 1.02
  Line, horizontal, semi                   60                 3.00
  Line, slope 2:1 (x-major)                60                 3.92
  Line, slope 2:1, semi                    60                 6.17
  Line, vertical or slope 1:2 (y-major)    60                 7.18
  Line, vertical or slope 1:2, semi        60                 9.21
```
```
  Transfer                              Setup  Per row  Per pixel
  GP0(02h) fill                            30        7       0.06
  GP0(80h) VRAM to VRAM                    50       11       1.54
  GP0(A0h) by DMA, 16-word blocks          30        2       0.88
  GP0(C0h) by DMA, 16-word blocks         170        3       1.50
```

#### v2 GPU (SCPH-1001, SCPH-7001)
```
  Primitive                             Setup  Per row  Per pixel
  Triangle, flat                           50        2       0.52
  Triangle, flat, semi                     50        5       0.78
  Triangle, gouraud                       200        2       1.01
  Triangle, gouraud, semi                 200        3       1.04
  Triangle, textured, cached              130        2       1.01
  Triangle, textured, cached, semi        130        3       1.04
  Triangle, textured gouraud, cached      295        2       1.00
  Triangle, textured 4bpp, uncached       170        6       1.62
  Triangle, textured 8bpp, uncached       420        5       2.25
  Triangle, textured 15bpp, uncached      130        4       3.48
  Triangle, tex 15bpp, uncached, semi     165        6       3.88
  Triangle, tex 4bpp, uncached, semi      170        7       1.71
  Triangle, tex 8bpp, uncached, semi      420        6       2.53
  Triangle, tex gouraud, cached, semi     295        3       1.04
  Triangle, tex gouraud 4bpp, uncached    295        6       1.62
  Triangle, tex gouraud 15bpp, uncached   295        4       3.48
  Quad, flat                               50        5       0.53
  Quad, flat, semi                         50       11       0.79
  Quad, gouraud                           335        3       1.02
  Quad, gouraud, semi                     335        6       1.04
  Quad, textured, cached                  215        3       1.02
  Quad, textured, cached, semi            215        6       1.04
  Quad, textured gouraud, cached          490        4       1.01
  Quad, textured 4bpp, uncached           220        9       1.69
  Quad, textured 8bpp, uncached           470        9       2.31
  Quad, textured 15bpp, uncached          215        9       3.49
  Quad, tex 15bpp, uncached, semi         215       14       3.90
  Quad, tex 4bpp, uncached, semi          220       10       1.88
  Quad, tex 8bpp, uncached, semi          470       12       2.64
  Quad, tex gouraud, cached, semi         490        6       1.04
  Quad, tex gouraud 4bpp, uncached        470        9       1.69
  Quad, tex gouraud 15bpp, uncached       470        9       3.49
  Rectangle, flat                          50        2       0.53
  Rectangle, flat, semi                    50        8       0.78
  Rectangle, textured, cached              50        2       0.53
  Rectangle, textured, cached, semi        50        8       0.78
  Rectangle, textured 4bpp, uncached       50        1       1.21
  Rectangle, textured 8bpp, uncached      300        1       1.88
  Rectangle, textured 15bpp, uncached      50        3       3.03
  Rectangle, tex 4bpp, uncached, semi      50        7       1.49
  Rectangle, tex 8bpp, uncached, semi     300        4       2.28
  Rectangle, tex 15bpp, uncached, semi     50        7       3.49
```
```
  Line (single segment)                 Setup            Per pixel
  Line, horizontal                         60                 1.02
  Line, horizontal, semi                   60                 0.95 (?)
  Line, slope 2:1 (x-major)                60                 3.09
  Line, slope 2:1, semi                    60                 4.35
  Line, vertical                           60                 4.86
  Line, vertical, semi                     60                 7.62
  Line, slope 1:2 (y-major)                60                 5.01
  Line, slope 1:2, semi                    60                 8.19
```
```
  Transfer                              Setup  Per row  Per pixel
  GP0(02h) fill                            30        5       0.07
  GP0(80h) VRAM to VRAM                    80       24       1.11
  GP0(A0h) by DMA, 16-word blocks          80        1       0.87
  GP0(C0h) by DMA, 16-word blocks          40        2       1.09
```

#### Notes
- Semi is semi-transparency. All four blend modes of GP0(E1h) cost the same.
- Dithering does not change any of the figures.
- Cached means the texels are already in the [texture cache](texture-caching.md),
  for example a primitive smaller than the cache block or a texture window that fits
  in one: up to 64x64 texels at 4bpp, 64x32 at 8bpp and 32x32 at 15bpp. All windows
  up to that size cost the same from the second draw on (128x128 pixel rectangles and
  quads, 8x8 to 256x256 windows, both GPUs). With a larger window texels are loaded
  again in each draw. The rectangle with a 128 texels wide window costs the uncached
  figure.
  The texture depth does not matter for cached texels. Uncached means the cache (and CLUT
  cache) was invalidated with GP0(01h) before the draw and the texture is mapped
  1:1, so no texel is fetched twice. Most textured primitives fall in between.
- The setup of 4bpp and 8bpp uncached primitives includes loading the CLUT, see
  [CLUT cache](texture-caching.md#clut-cache) for what a load costs.
- Rectangles cost the same with a raw texture and a modulated one. Gouraud
  shading on a textured polygon adds setup and leaves the per-pixel cost of the
  textured polygon unchanged.
- A semi-transparent textured rectangle whose texels are cached costs what an
  untextured semi-transparent rectangle costs (4bpp and 15bpp, blend modes 0
  and 3). A single cached 16x16 semi-transparent rectangle takes about 475 to
  505 cycles on the v0 GPU and 310 to 380 on the v2 GPU (225 to 255 and 185 to
  210 when opaque), with the fixed-size and the variable-size command alike.
- Drawing a sprite twice: this is about a sprite drawn after GP0(01h) and then
  drawn again without a texture window. If it fits in one cache block (see
  [Texture Caching](texture-caching.md)), it costs the cached figure the second
  time, also when it starts 8 or 16 texels into a block. In a larger sprite, a
  texel is still cached for the second draw only if no other texel of the same
  sprite uses its cache entry. A 4bpp 96x64 sprite costs about what 32 cached and
  64 uncached columns would, an 8bpp 96x32 one 32 cached and 64 uncached, and a
  15bpp 48x32 one 16 cached and 32 uncached. A 4bpp 128x64 or 64x128, 8bpp 32x64
  or 15bpp 64x32 sprite costs the uncached figure again (minus the CLUT load,
  which stays cached). Both GPUs.
- A textured quad not mapped 1:1 costs its cached figure plus a cost per
  texture cache miss, counting misses on the block geometry of
  [Texture Caching](texture-caching.md). Fitted over 1:1, 2:1 shrunk, 1:2
  enlarged and 45-degree rotated quads of 32 to 128 pixels square, the miss
  costs about 13 cycles on the v0 GPU, semi-transparent or not, and about 9.3 to
  9.9 on the v2 GPU (10.1 to 11.5 when semi-transparent). Texels are counted at
  the pixel's UV rounded half up. One figure fits the four mappings to within
  about 1100 cycles on the v0 GPU and 1500 on the v2 GPU (3800 for 15bpp
  semi-transparent). On the v2 GPU an enlarged semi-transparent quad pays more
  per miss, about 12.6 to 14 cycles.
- A quad is drawn as two triangles, so its per-row cost is about twice a
  triangle's on the v0 GPU, and 1.4 to 2.5 times on the v2 GPU. Unless it is flat and
  untextured, its setup is higher, too.
- The setup of untextured and cached primitives is the same on both GPUs. Setup
  figures are accurate to about 30 cycles. Per-row and per-pixel figures come
  from the same primitive drawn in eight shapes from 240x16 to 16x240, at two
  pixel counts. Two v2 consoles agree on them within 0.3 cycles per row.
- A primitive entirely outside the drawing area still costs its setup plus
  0.6 to 1.3 cycles for each row it would have covered (0 to 0.7 for gouraud and
  textured quads). A rectangle of width 0 costs as much as one outside the drawing
  area; one of height 0 costs only its setup. A triangle entirely outside
  can cost its setup alone (about 45 cycles). Take three flat triangles above and
  left of the drawing area. The one listed (64,64) (192,64) (64,192) walked its
  rows. The same one listed (64,192) (192,64) (64,64) did not, and neither did a
  triangle (192,64) (192,192) (64,192). Both GPUs.
- A primitive cut by the drawing area costs its setup plus the rows and pixels
  it draws. Pixels cut off the right of a drawn row cost nothing. Pixels cut
  off the left cost almost nothing: a rectangle 32 pixels wide on screen costs
  about 1 more cycle per row for every 256 pixels it extends past the left edge
  (0.004 cycles per clipped pixel per row on both GPUs, 0 to 768 clipped
  pixels). Moving the drawing area over a fixed primitive gives the same 0.004
  cycles per clipped pixel per row for flat rectangles and triangles, 0.008 for
  a gouraud triangle and 0.016 for gouraud and textured quads. Clipped pixels
  are not textured: an uncached 15bpp semi-transparent triangle with three
  quarters cut off costs about what its visible quarter costs. Rows cut off the
  top of a rectangle or triangle cost about 1 cycle each; rows cut off the
  bottom of a rectangle cost nothing. The order of a triangle's vertices does not change this. Both GPUs.
- A degenerate polygon (all vertices on one point or one row) draws nothing and
  is not skipped: flat untextured ones cost their setup, gouraud and textured ones
  cost more than a 1-pixel primitive of the same kind (for example about 460
  cycles for a gouraud quad).
- On the v2 GPU, scanning out the display slows drawing: with the display area
  cut to one line (GP1(07h) Y2=Y1+1) a large flat quad draws about 5% faster,
  and the v2 figures here include that cost. Disabling the display with GP1(03h)
  does not remove it. A 640x480i 24bpp display costs another 5 to 10%. The v0
  GPU draws, fills and copies at the same speed in every display mode. Its uploads and
  downloads take the same time at every horizontal resolution (240-line mode).
- How much slower the v2 GPU is while lines are being displayed depends on the
  horizontal resolution. In vblank the resolution makes no difference. For a 240x96
  area in 240-line mode, compared with vblank:
```
                                   256 pixels  320 pixels  640 pixels  640, 24bpp
  Rectangle, flat                     +4%         +5%         +7%        +10%
  GP0(80h) VRAM to VRAM               +4%       +5 to 7%    +7 to 8%      +9%
  GP0(02h) fill                     +3 to 6%    +5 to 8%   +11 to 13%  +19 to 22%
  GP0(A0h) by DMA, 16-word blocks   +1 to 2%    +1 to 2%      +2%         +2%
  GP0(C0h) by DMA, 16-word blocks   below 1% at every resolution
```
- A GP0(80h) copy opens one VRAM page for every 128 pixels of width in each row it
  writes (seen on the v0 GPU's VRAM bus). The per-row figure above is the cost of
  one such page open: rows in the formula are the rows times the number of
  128-pixel pieces in the width (the width divided by 128, rounded up). The first
  page of a row is not cheaper: at widths
  128, 256, 384 and 512 and heights 1 to 128, each 128 pixels of width adds the
  same 165 (v2) or 209 (v0) cycles per row. The v2 figures fit within about 1000
  cycles up to 16384 pixels. A 240x240 copy takes 5% more than they predict, copies
  of 64 to 1000 pixels up to about 30% less, and smaller ones up to two thirds
  less. The cost steps
  up at widths 129, 257 and 385: by about 16 cycles per row on the v0 GPU and
  25 to 37 on the v2 GPU. The 128 pixels are
  counted from the copy's own left edge: source and destination X (0, 1, 32, 64,
  96, 127 or 128) change the cost by less than 1% at widths of 64 and more, except that an
  odd X made a 64x128 copy 4% slower on a SCPH-9002. At widths 16 to 32, an odd X costs
  the same as an even one on the v0 GPU. On the v2 GPU an odd source X makes the copy up
  to 4% slower. An odd destination X makes it 4 to 6% slower at widths 16 and 32, but not
  at 17. Both together cost up to 8%. All odd X tried (1, 3, 7, 15 and 31) are alike, and
  the even ones (2 and 16) are like 0. On the v0 GPU a 256x16 copy and a
  128x32 one take the same time and a 16x256 copy of the same 4096 pixels is
  about 37% slower. On the v2 GPU 256x16 and 128x32 also match, and 16x256 is
  about 95% slower.
- A GP0(80h) copy onto the same rows costs the same as one onto other rows,
  overlapping its source or not (318x1 to 318x32, and 64 and 160 wide, with the
  destination one pixel left, right, up or down, onto itself, or elsewhere).
- GP0(E6h) bit 0 (set the mask bit) does not change the cost of a flat
  rectangle. With bit 1 set (draw only to unmasked pixels), each primitive
  measured (flat and textured rectangles and quads) costs what it costs when
  semi-transparent, for example 1.53 (v0) and 0.78 (v2) cycles per pixel for a
  flat rectangle and 4.84 and 3.49 for an uncached 15bpp one. A flat rectangle
  costs the same when every pixel under it is masked and nothing is drawn.
  Lines behave in the same way: bit 0 costs nothing, and with bit 1 set an opaque line
  (flat horizontal, vertical, 2:1 and 1:2, and gouraud horizontal) takes as long as a
  semi-transparent one, also when all its pixels are masked. Both GPUs.
- With GP0(E6h) bit 1 set (draw only to unmasked pixels), a GP0(80h) copy costs
  extra: exactly 1 cycle per pixel on the v0 GPU, and on the v2 GPU about 0.25
  cycles per pixel for rows of 64 pixels or more (5 to 7 cycles for a row of 8
  to 32 pixels), paid for every row copied.
- Large untextured primitives on the v2 GPU vary by up to about 9% between
  identical draws, on the v0 GPU by up to about 2%.
- Fully transparent texels (0000h) are skipped but not free. The example is a raw
  15bpp 64x64 rectangle whose texels are all 0000h, compared with one with
  visible texels. When the texels are cached, it draws about 0.08 cycles per
  pixel faster on the v0 GPU and 0.02 faster on the v2 GPU. When they are not,
  it draws 0.26 (v0) and 0.35 (v2) faster.
- Opaque rectangles are drawn in pixel pairs: an odd width costs the same as the
  even width below it, at even and odd X alike.
- On the v2 GPU, rectangles narrower than 8 pixels cost more per row: about 4.5
  cycles per row in total at widths 1 to 3 and 5 at widths 4 and 5. A
  semi-transparent rectangle, untextured or with cached texels, costs 5 to 6
  more cycles per row at widths 16 and 32 than at 15 and 31.
- Line pixels are the pixels drawn along the line (its length along the major
  axis). Gouraud shading adds about 40 to 90 cycles of setup to a
  line and leaves its per-pixel cost unchanged. A line's per-pixel cost depends on how many
  rows it crosses: on the v0 GPU each pixel of a vertical line opens a new VRAM
  row, while a horizontal line keeps one row open, so the per-pixel figures
  above include the per-scanline cost of the slope they were measured at. Read
  as 2 cycles per pixel plus a per-scanline cost, the v0 x-major 2:1 slope gives
  about 3.8 cycles per scanline (4 cycles per pixel plus about 4.3 per scanline
  when semi-transparent), and the v2 x-major
  2:1 slope about 2.2 (4.7 when semi-transparent). At 45 degrees a 64-pixel flat
  line takes about 500 cycles on the v0 GPU and 340 to 370 on the v2 GPU. Other
  slopes were not measured.
- In a poly-line, each segment is set up while the one before it is drawn, so a
  segment costs whichever takes longer. An opaque horizontal segment costs its pixels
  plus about 13 cycles. A gouraud segment never costs less than about 80 cycles, so
  splitting a gouraud line into segments shorter than about 64 pixels makes it
  slower: 192 pixels take about 370 cycles in one segment and 760 in eight (flat:
  about 290 and 390). Both GPUs are alike here. Slanted and vertical segments cost
  more per pixel but have the same 80-cycle minimum when gouraud.
- A line cut by the drawing area pays for the hidden pixels it passes before
  reaching the visible part: about 1 cycle per hidden pixel for horizontal and
  vertical lines, 1.5 for 2:1 and 1:2 slopes and 2 at 45 degrees, on both GPUs,
  flat or gouraud. Hidden pixels after the visible part cost nothing when the
  line leaves the drawing area through its top or bottom edge, at any slope.
  When it leaves through the right edge, they cost about 1 cycle per scanline
  the hidden part crosses on the v0 GPU and 0.75 to 1.0 on the v2 GPU (so 0.5
  per pixel at a 2:1 slope and nothing for a horizontal line), whatever the
  slope, direction and vertex order. Which end is "before" follows the drawing order:
  horizontal, 2:1 and 45-degree lines are drawn from left to right and 1:2
  lines from top to bottom whatever the vertex order, while a vertical line is
  drawn from its second vertex. A poly-line of two collinear horizontal
  segments behaves like one horizontal line.
- On the v2 GPU the horizontal semi-transparent line fits between 0.89 and 1.09
  cycles per pixel depending on the blend mode, which is within the scatter of
  that GPU's 16-pixel chunks (see
  [Texture Caching](texture-caching.md#drawing-over-the-texture-being-sampled)).
- GP0(A0h) uploads by DMA in 16-word blocks take about the same time on both GPUs;
  GP0(C0h) downloads of 32x32 and more take 27 to 34% less time on the v2 GPU.
  Uploads take less time per word the larger the blocks are, downloads up to blocks of
  8 words. In cycles per block, from the CHCR write to the end of the DMA:

    ```
      Words per block             1     2     4     8     12    16
      GP0(A0h), both GPUs         11.4  13.0  14.2  18.3  23.3  27.2
      GP0(C0h), v2 GPU            9.1   10.2  13.3  16.3  25.6  35.0
      GP0(C0h), v0 GPU            9.1   10.2  13.3  23.5  35.7  51.0
    ```

- On the v2 GPU an upload to an odd X takes 1 to 2% longer at widths of 16 and 32 pixels, and less than 1% at 64 and more.
  An odd X makes no difference to downloads, nor to anything on the v0 GPU.
- The 4bpp uncached quad and rectangle rows fit their eight shapes only to within
  about 600 cycles: they cost more at 120x128 and less at 240x64 than rows and
  pixels predict.
- The figures were taken with the display enabled (320x240, 15bpp, NTSC)
  showing the drawn area, drawing at the top left of VRAM.
- In 480-line interlaced mode with GP0(E1h) bit 10 clear, the lines of the
  displayed field are not drawn and cost almost nothing: flat, semi-transparent
  and uncached textured rectangles take half their bit-10-set time plus 0 to 1.7
  cycles per skipped line, in either field. The drawn lines cost as usual. Both
  GPUs.
- In PAL mode everything takes as long as in NTSC mode, and a PAL console (SCPH-9002) is
  as fast as an NTSC one. A PAL frame is about 20% longer, so there is that much more
  time to draw. Compared were 16 kinds of primitives and transfers at 240x64 and
  64x240 pixels, on both GPUs.

The figures are produced by the gpu-timing test in
[pcsx-redux/nugget](https://github.com/pcsx-redux/nugget/tree/main/tests/gpu/timing).<br/>
