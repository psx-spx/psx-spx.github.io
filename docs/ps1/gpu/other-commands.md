#   Other Commands
#### GP0(1Fh) - Interrupt Request (IRQ1)
```
  1st  Command           (Cc000000h)                    ;GP1.R.24
```
Requests IRQ1. Can be acknowledged via GP1(02h). This feature is rarely used.<br/>
Note: The command is used by Blaze'n'Blade, but the game doesn't have IRQ1
enabled. The written value (1F801810h) looks more like an I/O address than like a
command. It is not certain whether this is done intentionally, or is just a
bug.<br/>

#### GP0(03h) - Drawing Wait Time (v2 GPUs)
```
  1st  0-3   Extra time per row of pixels (0-15)        (power on: 0)
       4-23  Not used (no effect)
       24-31 Command                       (03h)
```
On v2 GPUs, this makes drawing slower. CPU cycles added for each row, with a value of N:
```
  Flat rectangle          N, for any width (measured from 16 to 1008 pixels)
  VRAM-to-VRAM copy       N for each 128 pixels of the row, rounded up. For
                          example, 4*N for 385 to 512 pixels
  GP0(02h) fill           0 up to about N=3, then N-3
```
A flat 64x200 rectangle takes 7168 CPU cycles with 0, and 2984 more with 15. A steep line
can take several times as long with 15. Sprites and semi-transparent rectangles are hardly
slowed down by small values.<br/>
Polygons are slowed down as well, also textured and shaded ones: with a value of 8, a
textured triangle of 64x100 pixels takes 4440 CPU cycles instead of 3648, and a textured
gouraud quad of 32x32 pixels takes 1998 instead of 1494.<br/>
What is drawn stays the same, and so do the contents of VRAM. The value can't be read back.
GP1(00h) doesn't change it, so it stays in place until the next GP0(03h) or a reset of
the console. Its purpose is unknown; it looks like a setting for the timing of the
video memory.<br/>
No game is known to use it on purpose, but some send it by accident. The usual cause is
a list node whose size is a word too large, so the GPU also gets the word behind the
packet. If that is the header of a 3-word node, it reads as GP0(03h), and the low
bits of the address in it are the value. For example, Silent Hill does this during the
black screen before its first scene in the fog: the European version sends 030A8AF8h,
which sets 8, and the US version 030A8F1Ch, which sets 12. Without a later GP0(03h), all
drawing after it is slower on v2 GPUs. Other games send different values all the
time.<br/>
The command waits in the FIFO until the drawing is finished, like GP0(E1h).<br/>
On v0 GPUs it does nothing, and doesn't wait, like GP0(00h).<br/>

#### GP0(00h) - NOP
This command takes up a slot in the FIFO like any other word, and waits as long as
anything sent before it is still waiting: the rest of the packet that is being drawn, or
another command. But if there is nothing like that, the GPU removes it without waiting
for the drawing to finish:
```
  Being drawn                             GP0(00h) sent behind it
  triangle, VRAM-to-VRAM copy             removed at once, as all words of the packet
                                          have left the FIFO
  quad, first triangle                    waits: the rest of the quad's packet is
                                          still in the FIFO
  quad, second triangle                   removed at once
  poly-line, before the last segment      waits: the next vertices are still in the FIFO
  poly-line, last segment                 removed at once
  any, with another command waiting       waits until that command is executed
```
While it can be removed at once, dozens of them in a row leave the FIFO empty. By
contrast, GP0(01h), GP0(1Fh), GP0(E1h), GP0(E2h) and GP0(E6h) wait in every case
until the drawing is finished.<br/>
It is used with parameter = 08A16Ch, or
rather 08FDBCh. The written value seems to be a bios/ram memory address, anded
with 00FFFFFFh. Maybe this is a bios bug.<br/>
GP0(00h) is often inserted between texture page and rectangle commands, but it is not
needed there. A textured rectangle sent right after GP0(E1h) always uses the new
texture page, on v0 and v2 GPUs, from the CPU and from a DMA list, with the GPU idle
or busy. The same goes for GP0(E2h) to GP0(E5h) right before a rectangle. It isn't
needed before polygons and lines either: the semi-transparency mode of GP0(E1h), the
texture window of GP0(E2h), and GP0(E3h) to GP0(E5h) always applied to the primitive
right behind them. This was measured with flat quads, textured and gouraud triangles,
lines and poly-lines of up to 16x16 pixels.<br/>
GP0(00h) with parameter 000000h, FFFFFFh or 08A16Ch changes nothing in GPUSTAT,
nothing in any of the GP1(10h) internal registers, and nothing in VRAM, on both
v0 and v2 GPUs. It has no effect that shows later either:
```
  Tested                               Result, v0 and v2
  texture cache and CLUT cache         both are kept (GP0(01h) flushes them)
  the next command: polygon, line,     drawn the same, with the settings of
  poly-line, rectangle, fill, copy     GP0(E1h..E6h) unchanged
  or upload
  a triangle, quad, copy or sprite     drawn the same, in the same time (to
  that is being drawn                  within 60 CPU cycles)
```
So apart from the slot in the FIFO, it does nothing that is known. What the display
shows was not checked.<br/>

#### GP0(04h..1Eh,E0h,E7h..FFh) - Mirrors of GP0(00h) - NOP
These do the same as [GP0(00h)](#gp000h-nop) on v0 and v2 GPUs, that is, nothing. All of
them were put through each test above, with five different parameters. They also take up a
slot in the FIFO, and don't wait for the drawing to finish if nothing sent before them is
still waiting.<br/>
