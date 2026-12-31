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

#### GP0(03h) - Unknown?
Unknown. Doesn't seem to be used by any games. On v2 GPUs, unlike the "NOP"
commands, GP0(03h) waits in the FIFO until the drawing is finished, so it is apparently
not a NOP there. On v0 GPUs it doesn't wait, like GP0(00h).<br/>

#### GP0(00h) - NOP (?)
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
The purpose of GP0(00h) is unknown. It is used with parameter = 08A16Ch, or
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
v0 and v2 GPUs. That is the whole of the state the GPU exposes for readback, so
whatever the command does, it leaves no observable trace.<br/>

#### GP0(04h..1Eh,E0h,E7h..FFh) - Mirrors of GP0(00h) - NOP (?)
Like GP0(00h), these commands take up a slot in the FIFO, but don't wait for the drawing to
finish if nothing sent before them is still waiting, on v0 and v2 GPUs alike; see
[GP0(00h)](#gp000h-nop). So maybe they are the same as GP0(00h). But the Drawing
Area/Offset commands GP0(E3h..E5h) don't wait either, so this alone doesn't mean that a
command has no function.<br/>
None of these changes GPUSTAT, any GP1(10h) internal register, or VRAM either,
on v0 or v2, for the same three parameters. On that surface they are
indistinguishable from GP0(00h) and from each other, and they behave the same
in the FIFO as well.<br/>
