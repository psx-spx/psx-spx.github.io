#   I/O Ports, DMA Channels, Commands, VRAM
#### GPU I/O Ports (`0x1f801810`, `0x1f801814`)
```
  Port        Name  Dir    Expl.
  0x1f801810  GP0   Write  Send GP0 Commands/Packets (Rendering and VRAM Access)
                    Read   Receive responses to GP0(C0h) and GP1(10h) commands
  0x1f801814  GP1   Write  Send GP1 Commands (Display Control) (and DMA Control)
                    Read   Receive GPU Status Register
```
GP0 has a 64-byte (16-word) command FIFO buffer, in addition to the command the
GPU is currently executing. Writing to a full FIFO does not stall the CPU and
does not drop the new word: the newest words overwrite the oldest queued ones.
Software must check GPUSTAT (or use DMA) before writing.<br/>
See [GP0 write FIFO](#gp0-write-fifo) below for the flags that report it, and
[GP0 FIFO overflow](#gp0-fifo-overflow) for what the GPU then executes.<br/>
Optionally, Port 1F801810h (Read/Write) can be also accessed via DMA2.<br/>
The communication between the CPU and the GPU is a 32-bit data-only bus called
the VBUS. Address line 2 is connected, to tell port 0 and port 1 apart. There are
no other address lines between the two chips.<br/>
Thus the GPU can be seen as a blackbox that executes 32-bit commands.<br/>

#### GPU Timers / Synchronization
Most of the Timers are bound to GPU timings, see<br/>
[Timers](../system/timers.md)<br/>
[Interrupts](../system/interrupts.md)<br/>

#### GPU-related DMA Channels (DMA2 and DMA6)
```
  Channel                   Recommended for
  DMA2 in Linked Mode     - Sending rendering commands  ;GP0(20h..7Fh,E1h..E6h)
  DMA2 in Continuous Mode - VRAM transfers to/from GPU  ;GP0(A0h,C0h)
  DMA6                    - Initializing the Link List  ;Main RAM
```
Note: Before using DMA2, set up the DMA Direction in GP1(04h).<br/>
DMA2 is equivalent to accessing Port 1F801810h (GP0) by software.<br/>
DMA6 just initializes data in Main RAM (not physically connected to the GPU).<br/>

#### GP0 write FIFO
Words written to GP0, by the CPU or by DMA2, wait in the FIFO until the GPU
takes them. Which GPUSTAT bit reports its state depends on the DMA Direction
set with GP1(04h).<br/>
With GP1(04h)=1, bit 25 reads 0 once 9 words are counted in the FIFO behind a
busy GPU. That is the 10th or 11th word written, as the GPU has already taken one
or two. It comes before the 16 words are used up. Bit 25 goes back to 1 as the
GPU takes words. The count is 5 bits wide: bit 25 reads 1 again at the 33rd word
written and falls once 9 more are counted.
Waiting for bit 25 before each write is enough to stream any amount of data. That
includes a poly-line much longer than the FIFO: the GPU consumes it one segment
at a time, and a 60-vertex poly-line written this way draws completely. Without
the wait the CPU is not slowed down, and words are lost as described above.<br/>
The 9 words hold behind a drawing triangle, rectangle, fill or copy, and
during a quad's second triangle. During a quad's first triangle the quad's own
packet keeps its FIFO slots, so fewer words fit behind it:
```
  Quad kind                   Word at which bit 25 falls, first triangle
  flat (5 words)              5
  gouraud (8 words)           3
  textured (9 words)          2
  textured gouraud (12 words) 1
```
The quad keeps all of its words counted except those of one vertex: 4 of a flat
quad's 5, 6 of a gouraud quad's 8, 7 of a textured quad's 9 and 9 of a textured
gouraud quad's 12. A triangle, rectangle, fill or copy keeps none of its own
words counted once it draws. While a triangle is still in its setup (the first few
hundred cycles) the counts are also lower and vary between runs. The same
counts are seen on v0 and v2 GPUs.<br/>
Bit 26 is not a FIFO flag: it reads 0 while a command is still waiting for its
parameters, and it is 0 after each word of a poly-line, so it cannot pace
a stream. Bit 28 also reads 0 throughout such a stream.<br/>
DMA2 transfers:
```
  DMA2 mode  GP1(04h)  Result
  1 (block)  1         completes. Blocks of up to 8 words are intact (tested
                       with rectangles, 1-word blocks also with poly-lines),
                       blocks of 16 words lose words, and mostly those of 12
  1 (block)  2         hangs if a block ends inside a polygon or line command
                       (poly-lines included); blocks of whole commands are fine,
                       rectangles do not hang
  2 (list)   2         a 12-word node is transferred intact, a 240-word node
                       loses words; behind a busy GPU a node over 17 words
                       loses words (see below)
```
The hang comes from bit 28 being the DMA request in that mode. For polygon and
line commands it drops right after the command word and stays 0 until all the
parameters are in, so the block after the one with the command word does not
start. The transfer stops for good: CHCR stays busy, BCR shows exactly one block
gone, and GPUSTAT bits 25, 26 and 28 all read 0.<br/>
The same happens in linked-list mode (DMA2 mode 2, GP1(04h)=2) when a node ends
inside a polygon or line command, poly-lines included, with any number of its
parameters already sent: the next node is never fetched. CHCR stays busy, D2_MADR
holds the next node's address, and GPUSTAT bits 25, 26 and 28 read 0. Nothing
times out (no change in 3 seconds). The request drops as soon as the command word
arrives in the FIFO, even while an earlier command is still drawing. Rectangles,
GP0(02h), GP0(80h), GP0(A0h) and GP0(C0h) cut off inside their header do not hold
the request, and the list continues. GP1(01h) lets the list carry on, see
[GP1(01h)](display-control-commands-gp1.md#gp101h-reset-command-buffer).<br/>
Once the last word is taken, bit 28 comes back long before the command is
drawn, at a point that depends on the command. Counted in CPU cycles from the
last word, the same on v0 and v2 GPUs to within ~10 cycles:
```
  Command                         Bit 28 rises
  triangle                        after its setup, independent of size: flat
                                  and semi-transparent flat ~30-40, textured
                                  ~120-140, gouraud ~155-175, textured gouraud
                                  ~255-275
  quad                            when its first triangle is drawn, while the
                                  second one is still drawing
  poly-line                       when its last segment starts
  single line                     mono ~10-20, shaded ~80 (~120 when both
                                  vertices are the same point)
  rectangle, GP0(02h) fill        ~10
  GP0(80h) copy                   at once
```
A quad's first triangle starts drawing as soon as its own vertices are in,
before the rest of the packet arrives. So when the words are written slowly,
the quad releases bit 28 correspondingly sooner after its last word.<br/>
Bit 26 is the one that rises when the drawing is finished. With GP1(04h)=2, bits 25
and 28 rise together here, to within a few cycles. Between a quad's two halves bit
26 stays 0, and bits 25 and 28 go from 0 to 1 once, without a pulse. If the last
vertex has not been sent yet, all three stay 0 after the first half is drawn.<br/>
In linked-list mode the DMA request is only checked between nodes. The words
of one node are sent back to back: a long node is transferred at once even
while the GPU is still drawing, and then overflows the FIFO (see
[GP0 FIFO overflow](#gp0-fifo-overflow)). D2_MADR holds the
address of the next node to fetch. The DMA reads the next node header when the
GPU is not holding the request (above) and no word is queued in the FIFO. The GPU takes
the start of the next command out of the FIFO even while it draws (see the
table in [GP0 FIFO overflow](#gp0-fifo-overflow)), so behind a drawing triangle a chain
of 1-word nodes gets two nodes in, as the first one leaves the FIFO empty. Also behind a drawing
triangle, a chain of 2-, 4- or 8-word nodes, triangles or rectangles gets one node in, and a GP0(E1h) node plus a 3-word sprite node go
in as a pair. Then the list waits
until the GPU takes those words, which is after the command is drawn.<br/>
Header-only nodes (empty OT entries) add no words, so with the FIFO empty a chain
of them is walked to the end at about 10.2 CPU cycles per node, on v0 and v2 GPUs:
670 cycles for 64 nodes, 10500 for 1024 and 42000 for 4096. The rate is the same with
the GPU idle and behind a fill, a rectangle or a copy that is being drawn, with
addresses going up or down, and with the nodes 4 to 256 bytes apart. During a quad's first
triangle nothing is fetched, not even empty headers. The DMA acts up to ~200
cycles after GPUSTAT reports the request.<br/>
With a node made of
GP0(E6h), a 256x200 semi-transparent quad (GP0(2Ah)), GP0(68h) dots and
GP0(E6h):
```
  Node words  Result
  up to 17    correct
  19          the quad stops halfway (25376 of 51200 pixels drawn)
  21          the quad is not drawn, the dots are
  23 and up   the quad is cut short, the dots are lost or have wrong values
```
A small primitive does not make a long node safe: 16 dots after a 4x4
semi-transparent quad, in one 39-word node, are all lost. The same 39 words
behind a 256x200 quad, split into nodes of up to 8 words, are drawn correctly,
because the DMA waits for the GPU between nodes. The 17 words are 1 + 5 + 11:
the GP0(E6h), the quad's packet, which keeps its slots during the first
triangle, and the 11 words that fit behind it. Linking each primitive as its
own node avoids the problem. Several primitives can be packed into one node too, as
long as it has no more than 16 words, see below.<br/>
Every word sent to GP0 takes a slot in the FIFO. But some commands don't wait for the
drawing to finish: GP0(00h), GP0(04h..1Eh), GP0(E0h), GP0(E3h..E5h) and
GP0(E7h..FFh). The GPU takes them as soon as nothing sent before them is still waiting,
neither the rest of the packet being drawn nor another command. (Of these, 00h, 04h-08h, 1Eh, E0h, E3h-E5h, E7h, EFh, F0h, FAh, FBh and FFh were
tested in this way.) So behind a slow triangle, whose packet is no longer in the FIFO, 40
words of GP0(00h) are gone before the dots after them arrive, and the FIFO reads as
empty. They do have to wait, and fill the FIFO like all other words, behind a dot that
is not drawn yet, behind a quad during its first triangle, and behind a poly-line before
its last segment, as part of those packets is still in the FIFO. See the table in
[Other Commands](other-commands.md#gp000h-nop).<br/>
GP0(01h), GP0(1Fh), GP0(E1h), GP0(E2h), GP0(E6h) and all drawing and transfer commands
wait for the drawing to finish. GP0(03h) waits on v2 GPUs only.<br/>
GP0(E3h..E5h) still take effect in order: they apply to the primitives sent after them.
A triangle, quad or poly-line that is already being drawn is neither cut nor moved by
them, in either half of the quad.<br/>

#### Commands across Blocks and Nodes
To the GPU, everything that comes in on GP0 is one stream of words. It can't tell where
a DMA block or a list node ends, or whether a word is from the CPU. One node per
primitive, as many libraries make it, is only a convention. The rules for lists that are
made in another way:
```
  Several commands in one node     works
  Rectangle, GP0(02h), GP0(80h),   works, wherever it is cut; so does the data of an
  GP0(A0h), GP0(C0h) header cut    upload
  across two nodes
  Polygon or line cut across       the list hangs, as the GPU holds the request
  two nodes                        until the last word (see above)
  Node size                        up to 16 words are safe, more can lose words
```
16 words are safe because a node is only sent once the FIFO is empty. Larger nodes can
work for as long as the GPU keeps up, and then fail behind a large primitive.<br/>
If a header is cut behind a slow command, the words before the cut decide when the rest is
sent. This is the same on v0 and v2 GPUs:
```
  Command            Rest sent at once    Rest sent after the drawing
  A0h, C0h, 80h      cut after 1 word     cut after 2 or 3 words
  rectangle, 02h     cut after 1 or 2     cut after 3 words (textured)
  dot, GP0(68h)      cut after 1 word     -
```
In both cases all words arrive if the nodes have up to 16 words, and a node of 17 loses one
where the GPU has taken as much as it can before the cut (the last cut of the middle
column).<br/>

#### GP0 FIFO overflow
The FIFO is a ring of 16 words with a 5-bit count. A word sent to a full FIFO
replaces the oldest one, and the count goes on and wraps at 32. The read position
stays where it was. This is the same for words from DMA2 and from the CPU, and on v0
and v2 GPUs.<br/>
The GPU also holds the start of the next command outside of the ring while it draws.
Words that are taken while it draws (see above) are gone from the count, and all others
are included, GP0(00h) too. With M words sent behind that part, it then takes M mod 32
words, beginning with the slot of the first of them. Where that is more than 16 words,
it goes around the ring again and executes some of them twice.<br/>
For example, a node with nothing but GP0(68h) dots (2 words each, W0, W1, and so on)
behind a large triangle in a node of its own. The GPU holds W0. It has also read W1 by then,
which is still counted:
```
  Words   Count   Words executed, in this order
  18      17      W0-W17 (all)
  20      19      W0-W1, W18-W19, W4-W17, W18-W19
  32      31      W0-W1, W18-W31, W16-W17, W18-W31
  33      0       none, the GPU waits (see below)
  34      1       W0-W1
  40      7       W0-W1, W34-W39
  50      17      W0-W1, W34-W49
  66      1       W0-W1
  106     9       W0-W1, W98-W105
```
With an odd number of words lost, positions are taken as commands and commands as
positions. The result is the same behind a line, a poly-line, a rectangle, a fill, a
copy and the second triangle of a quad, if they were sent before the node. How much of
the next command the GPU holds depends on the command:
```
  Next command     Held     Remaining words
  GP0(E2h)         1 word   -
  GP0(68h) dot     1 word   the position is read early, and can't be
                            overwritten, but is still counted
  rectangle        2 words  size, texture coordinates and CLUT: read from the
                            ring when it is drawn. It waits until the count is
                            at least their number (1 or 2)
  GP0(02h)         2 words  the size, in the same way
  flat line        all      -
  flat triangle    1 word   read from the ring when it is drawn; it then takes 3
                            words, even if the count is lower by then (it wraps
                            below 0)
  flat quad        1 word   read from the ring when it is drawn; it waits until
                            the count is at least 4
  GP0(80h)         1 word   the same, for a count of at least 3
  GP0(A0h), (C0h)  1 word   can be overwritten as well
  shaded line      1 word   like a triangle. If the count wraps, the GPU also takes
                            2 words in the middle of the transfer (W12-W13 or
                            W28-W29 with dots behind the line)
```
So the vertices of a polygon or the size of a rectangle can be overwritten while it
waits, and it is then drawn with other words in their place. While a quad waits with a
count of 2 or 3, GPUSTAT bit 28 stays 0, which can stop a list for good, as described
above. With a count of 0 it reads 1. A waiting GP0(80h) leaves it at 1. Other commands were not measured as the
next command.<br/>
The words that a command still needs are counted like all others. If the count has wrapped
to 0 (or to 1, for a textured rectangle with a size), the GPU waits for them, with GPUSTAT
bit 26 at 0, and with bits 25 and 28 at 1. It then takes the next words that are sent as the
missing ones. For example, GP0(60h) with 34 words sent in all is not drawn, and the 35th
word becomes its size. With dots, the 34th word only makes the GPU draw the first dot. If that
word is the start of the next node, that command is lost.<br/>
If the slow command is in the same node as the words behind it, the GPU takes the next
command as soon as the setup of the slow one is done, in the middle of the transfer.
Which words it finds in the ring at that moment depends on the timing: with a large
triangle in front of the dots, it was W0-W1, W16-W17 or W32-W33 in different nodes.
The words after that follow the rules above. A line, poly-line or quad in the same
node can also lose its own last words.<br/>

#### GPU Command Summary
It is probably simpler for the MIPS software to see GPU commands as a collection
of bytes, but the GPU only sees 32-bit words being sent to it. The Sony
libraries fill up structures to send to the GPU using byte-level granularity.
From the GPU's point of view, it is much simpler to see these as bitmasks.<br/>
So when processing commands on GP0, the GPU will first inspect the top 3 bits
of the 32-bit command being sent. Depending on the value of these 3 bits,
further decoding of the other bits can be done.<br/>
Commands sent to GP1 are more simple in nature to decode.<br/>
<br/>
Top 3 bits of a GP0 command:
```
  0 (000)      Misc commands
  1 (001)      Polygon primitive
  2 (010)      Line primitive
  3 (011)      Rectangle primitive
  4 (100)      VRAM-to-VRAM blit
  5 (101)      CPU-to-VRAM blit
  6 (110)      VRAM-to-CPU blit
  7 (111)      Environment commands
```
Where each group is documented:

- Misc commands: [Clear Cache](#clear-cache) and [Quick Rectangle Fill](#quick-rectangle-fill) below, the rest (NOP, mirrors, IRQ) in [Other Commands](other-commands.md)
- [Polygon](render-polygon-commands.md), [Line](render-line-commands.md) and [Rectangle](render-rectangle-commands.md) primitives
- VRAM-to-VRAM, CPU-to-VRAM and VRAM-to-CPU blits: [Memory Transfer Commands](memory-transfer-commands.md)
- Environment commands, GP0(E1h) to GP0(E6h): [Rendering Attributes](rendering-attributes.md#gp0e1h-draw-mode-setting-aka-tpage)

Some GP0 commands require additional parameters, which are written (following
the initial command) as further 32bit values to GP0. The execution of the command
starts when all parameters have been received (or, in case of Polygon/Line
commands, when the first 3/2 vertices have been received).

Some bits are shared between primitives, such as the gouraud shading flag.

Unlike all the others, the environment commands are easier to see as a single
8-bit command. The rest of the document therefore refers to them by their full
8-bit value.

#### Clear Cache
```
  1st  Command           (01000000h)
```
The GPU has a small texture cache, in order to reduce VRAM access. This command
flushes it, for use when changing the VRAM. This is similar to how the CPU
i-cache must be flushed after writing new code and before executing it. The
command also flushes the CLUT cache.<br/>
The need for it depends on how the VRAM was changed:<br/>
```
  Texture changed by GP0(A0h) or GP0(80h) transfer   flushed automatically
  Texture changed by GP0(02h) fill or by drawing     needs GP0(01h)
  CLUT changed by any of the above                   needs GP0(01h)
```
The texture cache is flushed by any GP0(A0h), GP0(80h) or GP0(C0h) transfer,
even if it is for a different part of VRAM. The CLUT cache isn't flushed by
any of them, so changing a palette in place needs GP0(01h). Drawing something with a
different CLUT in between also works, but for a 256 color palette it has to be 8bpp, see
[CLUT cache](texture-caching.md#clut-cache).<br/>
GP1(00h) flushes both caches, GP1(01h) neither. Changing the texture page, or changing
between 4bpp and one of the other color depths, flushes the texture cache, see
[Texture Caching](texture-caching.md#changing-the-texture-page-or-the-color-depth).<br/>
Note that it is possible to abuse the texture cache by changing pixels in VRAM
that the GPU loaded in its cache. This creates unusual drawing effects, but it is
mostly seen in demos. At least one game draws over the texture it is sampling, see
[Texture Caching](texture-caching.md#drawing-over-the-texture-being-sampled).<br/>

#### Quick Rectangle Fill
```
  1st  Color+Command     (02BbGgRrh)  ;24bit RGB value (see note)
  2nd  Top Left Corner   (YyyyXxxxh)  ;Xpos counted in halfwords, steps of 10h
  3rd  Width+Height      (YsizXsizh)  ;Xsiz counted in halfwords, steps of 10h
```
Fills the area in the frame buffer with the value in RGB. Horizontally the
filling is done in 16-pixel (32-byte) units (see below masking/rounding).<br/>
The "Color" parameter is a 24bit RGB value, but the actual fill data is 16bit.
The hardware linearly converts the 24bit RGB value to 15bit RGB by dropping the
lower 3 bits of each color value. It additionally sets the mask bit (bit15) to
0.<br/>
Rectangle filling is not affected by the GP0(E6h) mask setting, acting as if
GP0(E6h).0 and GP0(E6h).1 are both zero.<br/>
This command is typically used to do a quick clear, as it'll be faster to run
than an equivalent Render Rectangle command.<br/>

#### VRAM Overview / VRAM Addressing
VRAM can be 1 MB or 2 MB. It is not mapped to the CPU bus, and can be
read/written only via I/O or DMA. The memory is used for:<br/>
```
  Framebuffer(s)      ;Usually 2 buffers (Drawing Area, and Display Area)
  Texture Page(s)     ;Required when using Textures
  Texture Palette(s)  ;Required when using 4bit/8bit Textures
```
1 MB VRAM is laid out as 512 lines of 2048 bytes each. 2 MB VRAM (only usable
on some arcade boards, not on consoles) is laid out as 1024 lines instead. It is
accessed via coordinates, ranging from (0,0)=Upper-Left to (N,1023)=Lower-Right.<br/>
```
  Unit  = 4bit  8bit  16bit  24bit   Halfwords   | Unit   = Lines
  Width = 4096  2048  1024   682.66  1024        | Height = 512/1024
```
The horizontal coordinates address memory in 4bit/8bit/16bit/24bit/halfword
units, depending on what data formats you are using. The units can also be mixed,
eg. a halfword-base address, plus a 4bit texture coordinate.<br/>
