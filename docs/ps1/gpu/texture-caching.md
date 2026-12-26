#   Texture Caching
The GPU has a 2 Kbyte Texture Cache.<br/>
There is also a CLUT cache of 256 colors (512 bytes), see [CLUT cache](#clut-cache).<br/>
If polygons with texture are displayed, the GPU needs to read these from the
frame buffer. This slows down the drawing process, and as a result the number
of polygons that can be drawn in a given timespan. To speed up this process the
GPU is equipped with a texture cache, so a given piece of texture need not
be read multiple times in succession.<br/>
The texture cache size depends on the color mode used for the textures.<br/>
In 4 bit CLUT mode it has a size of 64x64, in 8 bit CLUT it's 64x32 and in
15bitDirect is 32x32. All three are 2 Kbytes of VRAM: 16 halfwords by 64 rows in
4 bit mode, 32 halfwords by 32 rows in the other two. On v0 and v2 GPUs alike, an
8 bit 64x32 sprite drawn twice after GP0(01h) is fully cached the second time,
while the texels of a 32x64 one are not cached at all. A general speed up can be
achieved by setting up textures according to these sizes. For further speed gain a more precise knowledge of
how the cache works is necessary.<br/>

#### Cache blocks
The texture page is divided into non-overlapping cache blocks, each of a unit
size according to color mode. These cache blocks are tiled within the texture
page.<br/>
```
  +-----+-----+-----+--
  |cache|     |     |
  |block|     |
  |    0|   1 |    2   ..
  +-----+-----+--
  |..   |     |
```

#### Cache entries
Each cache block is divided into 256 cache entries, which are numbered
sequentially, and are 8 bytes wide. So a cache entry holds 16 4bit clut pixels,
8 8bit clut pixels, or 4 15bitdirect pixels.<br/>
```
  4bit clut:                 8bit clut and 15bitdirect:
  +----+----+----+----+     +----+----+----+----+----+----+----+----+
  |   0|   1|   2|   3|     |   0|   1|   2|   3|   4|   5|   6|   7|
  +----+----+----+----+     +----+----+----+----+----+----+----+----+
  |   4|   5|   6|   7|     |   8|   9|   a|   b|   c|   d|   e|   f|
  +----+----+----+----+     +----+----+----+----+----+----+----+----+
  |   8|   9|  ..           |  10|  11|  ..
  +----+----+--             +----+----+--
  |   c|  ..|               |  18|  ..|
  +----+--                  +----+--
  |  ..                     |  ..
```
The cache can hold only one cache entry by the same number. For example, if a
piece of texture spans multiple cache blocks and it has data on entry 9 of block
1, but also on entry 9 of block 2, these cannot be in the cache at once.<br/>

#### Changing the texture page or the color depth
The cache holds texels of one texture page only. Changing the page base (GP0(E1h) bits
0-4, or the texpage attribute of a polygon) flushes it, even if nothing is drawn from
the new page and the old one is selected again right after. A polygon that is too large
to be drawn still changes the page, so it flushes the cache, too.<br/>
Changing the color depth:<br/>
```
  Between 4bpp and 8bpp or 15bpp     flushes the cache
  Between 8bpp and 15bpp             keeps it, texels loaded at one are used at the other
```
Sending the same page and depth again flushes nothing, and neither does changing the
blend mode or dithering bits of GP0(E1h) or sending GP0(E2h..E6h) with unchanged
values. The same on v0 and v2 GPUs. For what flushes the cache after a change in VRAM, see
[Clear Cache](i-o-ports-dma-channels-commands-vram.md#clear-cache).<br/>

#### Drawing over the texture being sampled
A primitive can sample the area it is drawing to. Whether it sees its own pixels there
depends on when a cache entry is loaded, and on the GPU:<br/>

- A cache entry is loaded as a whole, when the first of its texels is needed. It then
  keeps what it holds, whatever is drawn over it.
- The v0 GPU has every earlier pixel in VRAM by the time an entry is loaded.
- The v2 GPU has a write buffer. It collects pixels and writes them 32 at a time, or 16
  at a time when it also has to read VRAM for each pixel: with a semi-transparent
  command (even if no texel has bit 15 set), or with the mask check of GP0(E6h) bit 1.
  It counts from the first pixel of the primitive, not from a fixed X position. It also
  loads the next cache entry early, before a full buffer is written.

For example, a 15bpp sprite drawn 16 pixels to the right of its own texels, in the same
row. 0 is an original texel, 1 a pixel that this sprite has drawn, 2 a copy of such a pixel:<br/>
```
  Pixel            0               16              32              48
  v0               0000000000000000111111111111111122222222222222223333333333333333
  v2, opaque       0000000000000000000000000000000000001111111111110000000000000000
  v2, semi         0000000000000000000011111111111100002222222222220000333333333333
```
This is the same for rectangles, triangles and quads, and at 4bpp, 8bpp and 15bpp. On the
v2 GPU a write sometimes comes later than shown, so the result is not always the same.<br/>
The end of a row empties the write buffer. But in primitives up to 32 pixels wide (16 or less
if semi-transparent), the first cache entry of a row is loaded before the row above is
written, and now and then one or more of the next entries, too.<br/>
The same can happen between two primitives on the v2 GPU: the second one sometimes reads its
first few texels (up to 12 were seen at 15bpp) before the last pixels of the first one are
written. In a test with rectangles one row high it did so in about 3% of the cases. GP0(01h) or
GP0(E1h) between the two does not prevent it. Waiting for GPUSTAT.26 and GPUSTAT.28 does. The v0
GPU never did it.<br/>

#### CLUT cache
The GPU draws with a copy of the CLUT, and keeps that copy between drawing commands. It
is loaded as a whole (16 or 256 colors) when a primitive needs a CLUT that is not
there, even if the primitive uses only a few of the colors or lies outside the drawing
area. Changes to the CLUT in VRAM are not seen before the next load. So after changing
a palette, send GP0(01h).<br/>
What decides about a load is the X and Y position in the CLUT attribute (bit 15 of it
is ignored). The texture page does not matter. Primitives without a texture and 15bpp
ones leave the cache alone, whatever their CLUT attribute is.<br/>
Colors 0-15 and colors 16-255 are tracked separately:<br/>
```
  Primitive   In the cache                            Colors loaded
  4bpp        0-15 are from its CLUT                  none
  4bpp        0-15 are from another CLUT              0-15
  8bpp        0-15 and 16-255 are from its CLUT       none
  8bpp        only 16-255 are from its CLUT           0-15
  8bpp        16-255 are not from its CLUT            0-255
```
For example, these three primitives drawn one after the other:<br/>
```
  Primitive            Colors loaded   In the cache afterwards
  8bpp, CLUT A         0-255           all from A
  4bpp, CLUT B         0-15            0-15 from B, 16-255 still from A
  8bpp, CLUT A again   0-15            all from A
```
If CLUT A was changed in VRAM after the first one, without GP0(01h), the third one shows
new colors 0-15 and old colors 16-255. Drawing with CLUT A again right away, at the same
color depth, loads nothing and shows only old colors. So neither giving the same CLUT again nor
using another one in between is always enough to reload a palette. To reload all 256 colors, send GP0(01h), or draw
something at 8bpp with another CLUT in between (a rectangle outside the drawing area will do).
For a 4bpp palette, any other CLUT in between is enough, at 4bpp or 8bpp.<br/>
A 4bpp primitive after an 8bpp one with the same
CLUT loads nothing. The same on v0 and v2 GPUs.<br/>
A load takes this long, in CPU cycles (33.8688 MHz):<br/>
```
  Colors loaded        v0 GPU   v2 GPU
  16 (4bpp)                21       25
  0-15 (8bpp, see above)   21       25
  0-255 (8bpp)            265      275
```
This is about one cycle per color, plus 5 to 10, and comes on top of the drawing time.
Rectangles of 1x1 to 64x64 pixels pay the same, within 3 cycles on the v0 GPU, and
within 5 (16 colors) or 13 (256 colors) on the v2 GPU.<br/>
