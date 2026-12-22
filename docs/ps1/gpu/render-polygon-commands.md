#   Render Polygon Commands
When the upper 3 bits of the first GP0 command are set to 1 (001), then the command can
be decoded using the following bitfield:
```
  0-7   R0     Polygon color       (or first vertex color if IIP=1, ignored if TGE=1)
  8-15  G0     Polygon color       (or first vertex color if IIP=1, ignored if TGE=1)
  16-23 B0     Polygon color       (or first vertex color if IIP=1, ignored if TGE=1)
  24    TGE    Texture Color Mode  (0=Shaded/Modulated, 1=Raw)
  25    ABE    Semi-transparency   (0=Off, 1=On) (if textured: texture bit15 must also be set)
  26    TME    Texture Mapping     (0=Off, 1=On)
  27    VTX    Vertex Count        (0=Triangle, 1=Quad)
  28    IIP    Shading             (0=Flat, 1=Gouraud)
  29-31 CODE   Command             (always 1 for polygons)
```
(Bit names are known from the documentation Sony released for the .TMD and .PMD
file formats, and seem to match their PS2 GS counterparts as well.)

Subsequent data sent to GP0 to complete this command will be the vertex data for the
command. The meaning and count of these words will be altered by the initial flags
sent in the first command.

If doing flat rendering, no further color will be sent. If doing gouraud shading,
there will be one more color per vertex sent, and the initial color will be the
one for vertex 0.

If doing textured rendering, each vertex sent will also have a U/V texture coordinate
attached to it, as well as a CLUT index.

So each vertex data can be seen as the following set of words:
```
Color      xxBBGGRR               - optional, only present for gouraud shading
Vertex     YYYYXXXX               - required, two signed 16-bit values
UV         ClutVVUU or PageVVUU   - optional, only present for textured polygons
```

The upper 16 bits of the first two UV words contain extra information. The first
word holds the [Clut index](rendering-attributes.md#clut-attribute-color-lookup-table-aka-palette). The
second word contains [texture page information](rendering-attributes.md#tpage-attribute-parameter-for-textured-polygon-commands).
Any further clut/page bits should be set to 0.


So for example, a solid flat blue triangle of coordinate (10, 20), (30, 40), (50, 60)
will be drawn using the following draw call data:
```
20FF0000
00100020
00300040
00500060
```

And a quad with gouraud shading texture-blend will have the following structure:
```
2CR1G1B1
Yyy1Xxx1
ClutV1U1
00R2G2B2
Yyy2Xxx2
PageV2U2
00R3G3B3
Yyy3Xxx3
0000V3U3
00R4G4B4
Yyy4Xxx4
0000V4U4
```

Some combinations of these flags can be seen as nonsense however, but it's important
to realize that the GPU will still process them properly. For instance, specifying
gouraud shading without modulation will force the user to send the colors for
each vertex to satisfy the GPU's state machine, without them being actually used for
the rendering.

#### Notes
Polygons are displayed up to &lt;excluding\> their lower-right coordinates.<br/>
Quads are internally processed as two triangles, the
first consisting of vertices 1,2,3, and the second of vertices 2,3,4. This is an
important detail, as splitting the quad into triangles affects the way colours
are interpolated.<br/>
The two triangles are also staged one after the other. Until the first
triangle is drawn, the quad's packet keeps its slots in the GP0 FIFO and the
DMA request (GPUSTAT bit 28) stays 0, so a DMA2 linked list does not advance,
not even through empty nodes. Both come back while the second triangle is
drawn. The first triangle takes as long as the same triangle drawn on its own.
See [GP0 write FIFO](i-o-ports-dma-channels-commands-vram.md#gp0-write-fifo).<br/>
Within the triangle, the ordering of the vertices doesn't matter on
the GPU side (a front-back check, based on clockwise or anti-clockwise
ordering, can be implemented at the GTE side).<br/>
Of the polygons, dither enable (in texture page command) affects ONLY those that do
use gouraud shading or modulation. Lines are dithered too, rectangles are not.<br/>
