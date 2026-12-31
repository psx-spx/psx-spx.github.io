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
not a NOP there. On v0 GPUs it is taken at once, like GP0(00h).<br/>

#### GP0(00h) - NOP (?)
Once this command is the next word in the FIFO, the GPU takes it at once, even while
it is still drawing or copying. So dozens of them in a row behind a VRAM-to-VRAM transfer
leave the FIFO empty. Behind another command that has to wait, they wait too, and take
up a slot each like any other word. By contrast, GP0(01h), GP0(1Fh), GP0(E1h),
GP0(E2h) and GP0(E6h) always wait until the transfer is finished.<br/>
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
Like GP0(00h), the GPU takes these commands at once when they are next in the FIFO, even
while it is still drawing, on v0 and v2 GPUs alike. So maybe they are the same as
GP0(00h). But it does the same with the Drawing Area/Offset commands GP0(E3h..E5h),
so this alone doesn't mean that a command has no function.<br/>
None of these changes GPUSTAT, any GP1(10h) internal register, or VRAM either,
on v0 or v2, for the same three parameters. On that surface they are
indistinguishable from GP0(00h) and from each other, and they behave the same
in the FIFO as well.<br/>
