#   GPU (MISC)
#### Perspective (in-)correct Rendering
The PSX doesn't support perspective correct rendering: Assume a polygon to be
rotated so that its right half becomes more distant from the camera, and its
left half becomes closer. Due to the GTE's perspective division, the right half
should appear smaller than the left half.<br/>
The GPU supports only linear interpolations for rendering. That is correct for
the X and Y screen coordinates. They are still linear to each other, even after
perspective division, since both are divided by the same value.<br/>
However, texture coordinates (and Gouraud shaded colors) are NOT linear to the
screen coordinates. So the linear interpolated PSX graphics often look rather
distorted, especially for textures that contain straight lines. For color
shading the problem is less obvious, since shading is somewhat blurry
anyway.<br/>

#### Perspective correct Rendering
For perspective correct rendering, the polygon's Z-coordinates would need to be
passed from the GTE to the GPU. The GPU would then need to use those
Z-coordinates to "undo" the perspective division for each pixel. That would
require some additional memory, and especially a powerful division unit, which
isn't implemented in the hardware.<br/>
As a workaround, you can try to reduce the size of your polygons. The
interpolation errors increase in the center region of larger polygons. Reducing
the size would be only required for polygons that occupy a larger screen region
(which may vary depending on the distance to the camera).<br/>
Ie. you may check the size AFTER perspective division. If it's too large, then
break the polygon into smaller parts, using the original coordinates, NOT the
screen coordinates. Then pass the fragments to the GTE another time.<br/>
Again, perspective correction would be relevant only for certain textures. It is
not relevant for randomly dithered textures like sand, water, fire, grass, nor
for untextured polygons, nor for 2D graphics. You may exclude those from size
reduction.<br/>

#### Gaps between subdivided Polygons
Subdividing a polygon leaves gaps (cracks) along the edges it shares with its
neighbours. The new vertex in the middle of a divided edge is projected and rounded to
integer screen coordinates on its own, so it does not land exactly on the straight edge
the neighbour draws. The crack appears where a divided polygon meets an undivided one (a
vertex in the middle of the neighbour's edge), or one whose vertex there has other
coordinates.<br/>
If both polygons use the same screen coordinates for the new vertex, there is no crack.
There is none either if the vertex lies exactly on the edge, for example halfway along
an edge whose width and height are both even. Aligning the 3D geometry to a coarse grid
reportedly does not help, as the projected vertices are still rounded.<br/>
It depends on which way the rounding moves the new vertex. If it ends up on the side of
the undivided polygon, the two overlap and there is no crack. If it ends up on the side
of the divided one, there is a crack in most cases (44 to 100% of the edges up to 20
pixels long, depending on the slope and the rounding). With X and Y at most half a pixel
off, cracks are one pixel thick. With up to three quarters of a pixel they are up to two
pixels thick. Edges of up to about 220 pixels had cracks of up to 120 pixels. The same on
v0 and v2 GPUs.<br/>
The fix given in Sony's developer seminar material ("Speeding up Polygon
Division", Summer 1997) is to draw a "fill"
triangle for every outer edge that was divided: for an edge from vertex A to
vertex B with new midpoint M, draw the triangle A,M,B. This closes the cracks: none was
left at any slope tried. It also does no harm to the coverage if the neighbour was divided
at the same M, but the triangle then covers a thin line of pixels of one of the two
polygons, so it needs matching colors. The same material notes that back face culling
is needed for these triangles.<br/>
It also lists back face culling, lighting and Z sorting as steps done once per
original polygon, before dividing it, and uses the polygon's furthest vertex as
the Z sort point.<br/>

#### 24bit RGB to 15bit RGB Dithering (enabled in texture page attribute)
For dithering, VRAM is broken into 4x4 pixel blocks. Depending on the location in
that 4x4 pixel region, the corresponding dither offset is added to the 8bit
R/G/B values. The result is saturated to +00h..+FFh, and then divided by 8,
resulting in the final 5bit R/G/B values.<br/>
```
  -4  +0  -3  +1   ;\dither offsets for first two scanlines
  +2  -2  +3  -1   ;/
  -3  +1  -4  +0   ;\dither offsets for next two scanlines
  +3  -1  +2  -2   ;/(same as above, but shifted two pixels horizontally)
```
POLYGONs (triangles/quads) are dithered ONLY if they do use gouraud shading or
modulation.<br/>
LINEs are dithered (no matter if they are mono or do use gouraud shading).<br/>
RECTs are NOT dithered (no matter if they do use modulation or not).<br/>

#### Shading
The GPU has a shading function, which will scale the color of a primitive to a
specified brightness. There are 2 shading modes: Flat shading, and gouraud
shading. Flat shading is the mode in which one brightness value is specified
for the entire primitive. In Gouraud shading mode, a different brightness value
can be given for each vertex of a primitive, and the brightness between these
points is automatically interpolated.<br/>

#### Semi-transparency
When semi-transparency is set for a pixel, the GPU first reads the pixel it
wants to write to, and then calculates the color it will write from the 2
pixels according to the semi-transparency mode selected. Processing speed is
lower in this mode because additional reading and calculating are necessary.
There are 4 semi-transparency modes in the GPU.<br/>
```
  B=Back  (the old pixel read from the frame buffer)
  F=Front (the new semi-transparent pixel)
  * 0.5 x B + 0.5 x F    ;aka B/2+F/2
  * 1.0 x B + 1.0 x F    ;aka B+F
  * 1.0 x B - 1.0 x F    ;aka B-F
  * 1.0 x B +0.25 x F    ;aka B+F/4
```
For textured primitives, bit 15 of each CLUT entry (4-bit and 8-bit textures) or of
each texel (15-bit textures) acts as a semi-transparency flag and determines whether
to apply semi-transparency to the pixel or not. If the semi-transparency flag is
off, the new pixel is written to VRAM as-is.<br/>
When using additive blending, if a channel's intensity is greater than 255, it
gets clamped to 255 rather than being masked. Similarly, if using subtractive
blending and a channel's intensity ends up being < 0, it's clamped to 0.<br/>
On dithered polygons, dithering comes before the blend: the dither offset is
added to F, F is saturated and divided by 8, and the blend is then done on 5bit
values, as (B+F)/2, B+F, B-F or B+(F/4), with the divisions rounding down and the
result clamped to 00h..1Fh. The blended result is not dithered again.<br/>

#### Modulation (also known as Texture Blending)
Modulation is a colour effect that can be applied to textured primitives.
For each pixel of the primitive it combines every colour channel of the fetched
texel with the corresponding channel of the interpolated vertex colour according
to this formula (Assuming all channels are 8-bit).<br/>
```glsl
  finalChannel.rgb = (texel.rgb * vertexColour.rgb) / vec3(128.0)
```
The v0 GPU drops the low 3 bits of the vertex colour first, so 81h to 87h act
like 80h there, see [Shaded Textures](versions.md#shaded-textures).<br/>
Using modulation, one can either decrease (if the vertex colour channel value is
< 128) or increase (if it's > 128) the intensity of each colour channel of the
texel, which is helpful for implementing things such as brightness effects.<br/>
Using a vertex colour of 0x808080 (ie all channels set to 128) is equivalent to
not applying modulation to the primitive, as shown by the above formula.<br/>
"Texture blending" is not meant to be confused with normal blending, ie an
operation that merges the backbuffer colour with the incoming pixel and draws
the resulting colour to the backbuffer. The PS1 has this capability to an extent,
using semi-transparency.<br/>

#### Draw to display enable
In 480-line interlaced mode, GP0(E1h).10=0 stops the GPU from drawing the lines
of the field that is currently being displayed. A row whose Y parity equals
GPUSTAT.31 at the moment it is drawn is skipped. So while GPUSTAT.31=1 only even
rows are written, and while it is 0 only odd rows are. This applies to polygons,
lines and rectangles as well as to GP0(02h) fills. A fill takes about half as
long with the rows skipped. With GP0(E1h).10=1 every row is drawn. See the
[status register](status-register.md#bits-13-and-31-in-480-line-interlaced-mode)
for when GPUSTAT.31 changes. It doesn't change during the vblank, so whatever is drawn
between the vblank IRQ and scanline Y1 gets the same rows in both fields: the odd ones
with an even GP1(05h) Y, the even ones with an odd Y. This was checked in NTSC with
rectangles drawn entirely inside the vblank before either field, on v0 and v2 GPUs.<br/>
A consequence is that a frame drawn in less than one field with the bit cleared
comes out with half of its lines missing. Drawing to the display area in 480i
either needs the bit set, or the frame redrawn on every field.<br/>
The v0 GPU (SCPH-1000) gets the first row of a GP0(02h) fill wrong. When that
row has the skipped parity, it is drawn anyway and the row after it is skipped
instead. So a fill starting at y=0 with parity 0 skipped writes rows 0, 3, 5 and
so on. From the third row on the skipping is normal, and a fill whose first row
has the kept parity is unaffected. This was seen on an SCPH-1000 at widths 16 and
640, starting at lines 0 and 40, in either field. The v2 GPU (SCPH-1001) does not
do it. Rectangles, polygons and lines skip the first row normally on the
SCPH-1000 too.<br/>
Which rows are skipped depends only on the VRAM Y coordinate and GPUSTAT.31, not on
where the drawing is: rectangles drawn beside, above or below the displayed part of
VRAM lose the same rows. An odd GP1(05h) Y inverts GPUSTAT.31, and with it the
skipped rows. PAL 480-line mode behaves in the same way. In 240-line modes, with
or without interlace, no rows are skipped.<br/>
