#   Render Rectangle Commands
Rectangles are drawn much faster than polygons. Unlike with polygons, gouraud
shading is not possible, and dithering isn't applied. The rectangle must have
horizontal and vertical edges, and textures cannot be rotated or scaled. The GPU
renders Rectangles as a single entity, without splitting them into two
triangles. Note that this is sometimes referred to as a "sprite".<br/>

The Rectangle command can be decoded using the following bitfield:
```
  0-7   R0    Rectangle color     (ignored if TGE=1)
  8-15  G0    Rectangle color     (ignored if TGE=1)
  16-23 B0    Rectangle color     (ignored if TGE=1)
  24    TGE   Texture Color Mode  (0=Shaded/Modulated, 1=Raw)
  25    ABE   Semi-transparency   (0=Off, 1=On) (if textured: texture bit15 must also be set)
  26    TME   Texture Mapping     (0=Off, 1=On)
  27-28 SIZ   Rectangle Size      (0=Variable, 1=1x1, 2=8x8, 3=16x16)
  29-31 CODE  Command             (always 3 for rectangles)
```

Therefore, the whole draw call can be seen as the following sequence of words:
```
Color         ccBBGGRR    - command + color; color is ignored when textured
Vertex1       YYYYXXXX    - required, indicates the upper left corner to render
UV            ClutVVUU    - optional, only present for textured rectangles
Width+Height  YsizXsiz    - optional, dimensions for variable sized rectangles (max 1023x511)
```

Unlike for textured polygons, the texture page must be set up separately for
Rectangles, via GP0(E1h). Width and Height can be up to 1023x511. However, the
maximum size of the texture window is 256x256, so the source data will be
repeated when trying to use sizes larger than 256x256.<br/>

Width and Height are masked to their field widths, Xsiz AND 3FFh and
Ysiz AND 1FFh, and unlike the Copy commands there is no case where a size of
zero means maximum. Nothing is drawn at all when either masked dimension comes
out as zero, which happens for raw widths of 0, 400h and 800h, and for raw
heights of 0 and 200h. A raw size above the mask wraps rather than clamping, so
Xsiz=401h draws a single column rather than 1024 of them, and Xsiz=7FFh draws
1023. Software that clamps its own sizes to 1024 can easily run into this: a
computed width of exactly 400h gives an empty rectangle.<br/>

If using a texture with a rectangle primitive, please note that the start U should be
even (an odd start V is fine). An unflipped rectangle that starts at an odd U shows
the wrong texel once per texture cache line: for every U that is a multiple of 16
(4bpp), 8 (8bpp) or 4 (15bpp), it shows the texel to its left. The first pixel of the
row is always right. For example, a 15bpp rectangle starting at U=9 shows
9,10,11,11,13,14,15,15. This is the same on v0 and v2 GPUs, and with or without the
texels in the texture cache. With a texture window, an odd start U can also show a
texel from outside of the window: with an 8-texel window at 4bpp, U=1 shows
1,2,3,4,5,6,7,8,1,2. An odd width is harmless: from an even start U, widths
of 1 to 33 pixels gave no wrong pixel at any color depth.<br/>

The reason is that the GPU draws these rectangles in pairs of pixels, counted from
the rectangle's own first column, including columns that the drawing area cuts off.
The first pixel of a pair is the texel at U, taken through the texture window. The
second is the texel to the right of that one, or the same texel again if the next
one is in another cache line. It does not go through the texture window. So with a
window of 8 texels, a 4bpp rectangle starting at U=1 shows 1,2,3,4,5,6,7,8 where the
last one should be texel 0: texel 8 is outside of the window. With X-Flip on a
v2 GPU none of this happens, at any start U.<br/>

#### Texture Origin and X/Y-Flip
Vertex & Texcoord specify the upper-left edge of the rectangle. Normally, screen
coords and texture coords are both incremented while rendering the rectangle
pixels.<br/>
Optionally, X/Y-Flip bits can be set in TPage.Bit12/13. These bits cause the
texture coordinates to be decremented instead of incremented. The X/Y-Flip bits
affect only Rectangles, not Polygons, nor VRAM Transfers.<br/>
With X-Flip, the first pixel uses texture coordinate U OR 1, so an even U starts
one texel further to the right than without X-Flip. With Y-Flip, the first row uses V,
regardless of whether V is even or odd.<br/>
Caution: X/Y-Flip is a v2 GPU feature, and is absent on the v0 GPU used by
early consoles such as the SCPH-1000.<br/>

#### Note
There are also two VRAM Transfer commands which work similarly to GP0(60h) and
GP0(65h). At 32x32 and 64x64 pixels, a GP0(80h) copy takes 0.45 to 0.6 times as long
as a 15bit rectangle whose texels are not in the Texture Cache, but about 3 times as
long as a rectangle whose texels are all cached. VRAM Transfers flush the Texture
Cache.<br/>
The difference is that VRAM Transfers do not clip to the Drawing Area boundary,
and do not support fully-transparent nor semi-transparent texture pixels. They
also do not convert color depths, eg. there is no 4bit texture to 16bit
framebuffer conversion.<br/>
