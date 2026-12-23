#   Macroblock Decoder (MDEC)
The MDEC is a JPEG-style Macroblock Decoder, that can decompress pictures (or a
series of pictures, for being displayed as a movie).<br/>

![MDEC block diagram](diagrams/mdec.svg)

[MDEC I/O Ports](#mdec-io-ports)<br/>
[MDEC Commands](#mdec-commands)<br/>
[MDEC Decompression](#mdec-decompression)<br/>
[MDEC Data Format](#mdec-data-format)<br/>



##   MDEC I/O Ports
#### 1F801820h - MDEC0 - MDEC Command/Parameter Register (W)
```
  31-0  Command or Parameters
```
Used to send command word, followed by parameter words to the MDEC. Usually,
only the command word is written to this register, and the parameter words are
transferred via DMA0.<br/>

#### 1F801820h.Read - MDEC Data/Response Register (R)
```
  31-0  Macroblock Data (or Garbage if there's no data available)
```
Reading while the output FIFO is empty does not wait. It returns whatever was on
the internal data bus last (eg. the word from the previous load, or an opcode),
and does not disturb the data that comes later.<br/>
The data is always output as an 8x8 pixel bitmap. So, when manually reading from
this register and using colored 16x16 pixel macroblocks, the data from four 8x8
blocks must be re-ordered accordingly. Usually, the data is received via DMA1,
which is doing the re-ordering automatically. For monochrome 8x8 macroblocks, no
re-ordering is needed. That works with DMA1 too.<br/>

#### 1F801824h - MDEC1 - MDEC Status Register (R)
```
  31    FIFO1  Data-Out Fifo Empty (0=No, 1=Empty)
  30    FIFO0  Data-In Fifo Full   (0=No, 1=Full, or Last word received)
  29    BUSY   Command Busy  (0=Ready, 1=Busy receiving or processing parameters)
  28    DREQ0  Data-In Request  (set when DMA0 enabled and ready to receive data)
  27    DREQ1  Data-Out Request (set when DMA1 enabled and ready to send data)
  26-25 ?      Data Output Depth  (0=4bit, 1=8bit, 2=24bit, 3=15bit)      ;CMD.28-27
  24    ?      Data Output Signed (0=Unsigned, 1=Signed)                  ;CMD.26
  23    STP    Data Output Bit15  (0=Clear, 1=Set) (for 15bit depth only) ;CMD.25
  22-19        Not used (always zero)
  18-16 ?      Current Block (0..3=Y1..Y4, 4=Cr, 5=Cb) (or for mono: always 4=Y)
  15-0  ?      Number of Parameter Words remaining minus 1  (FFFFh=None)  ;CMD.Bit0-15
```
The Current Block bits name the block that the decoder is working on or waiting
for (Cr, Cb, Y1..Y4; or always 4 for mono), whether output is waiting or not.
They do not name the block being read from the output: with one 15bpp macroblock
decoded and nothing read yet, they are 1 (Y2), while the next word to read
belongs to Y1. (This information is possibly passed to the DMA1 controller, so
that it knows if and how it must re-order the data in RAM.)<br/>
The Data-In FIFO holds 32 words. While the decoder is blocked by an undrained
output, bit 30 sets on the 32nd word written, and a 33rd word written then is
lost: it is not counted in bits 0-15, and the command stays busy waiting for
one more word.<br/>
An error message in older versions of Sony's MDEC library refers to bit 25 as
"RGB24". This is only correct because the library always keeps bit 26 set and
does not support grayscale mode. Even then, the bit is *cleared* in 24bpp
mode.<br/>

#### 1F801824h - MDEC1 - MDEC Control/Reset Register (W)
```
  31    Reset MDEC (0=No change, 1=Abort any command, and set status=80040000h)
  30    Enable Data-In Request  (0=Disable, 1=Enable DMA0 and Status.bit28)
  29    Enable Data-Out Request (0=Disable, 1=Enable DMA1 and Status.bit27)
  28-0  Not used (no effect)
```
The data requests are required to be enabled for using DMA (and for reading the
request status flags by software).<br/>
While the decoder still waits for parameters, the Data-Out request is set as long
as more than 25 words of output are ready. The last 25 words can still be read,
until the fifo-empty flag gets set. Once all parameters are used, it is set for
any amount of output, and cleared for the last word. This is the same at all four
depths.<br/>
A write to either MDEC register less than 7 clks after a write with the Reset
bit set is nearly always lost: an enable written right after the reset leaves both requests
disabled, and a command written right after it is ignored (up to 2 of 64 were taken). Writing E0000000h
(reset and enable at once) leaves the requests disabled as well. From code
already in the instruction cache, 6 instructions between the two writes, or 2
reads of 1F801824h, always work, whether the MDEC was idle, decoding, or
stalled on undrained output. The 6 instructions are counted with an empty write
buffer: with earlier stores still waiting in it, a status read after 6
instructions was once wrong. From code not in
the cache, the fetches change the spacing depending on where the two writes fall
in their cache lines, so use one of those two forms.<br/>
Reading 1F801824h that early returns garbage: a mix with the old status, or
whatever was on the bus last, such as an opcode. The first two reads after a
reset can both be wrong, the third was always right.<br/>

#### DMA
MDEC decompression uses a lot of DMA channels,<br/>
```
  1) DMA3 (CDROM)    to send compressed data from CDROM to RAM
  2) DMA0 (MDEC.In)  to send compressed data from RAM to MDEC
  3) DMA1 (MDEC.Out) to send uncompressed macroblocks from MDEC to RAM
  4) DMA2 (GPU)      to send uncompressed macroblocks from RAM to GPU
```
DMA0 and DMA1 should be usually used with a blocksize of 20h words. If
necessary, the parameters for the MDEC(1) command should be padded with FE00h
halfwords to match the 20h words (40h halfwords) DMA blocksize.<br/>
While the decoder still waits for parameters, the Data-Out request is set only
while more than 25 words of output are ready. DMA1 works with smaller blocksizes, except a blocksize of 1 word, which never completes. With
mono output and a blocksize of one 8x8 block (8 or 10h words), the last 3
blocks (4bpp) or 1 block (8bpp) of a decode stay below that level and only
leave as the decoder produces further output, 512 clks each. This did not
happen when the number of parameter words was a multiple of 20h. DMA1 puts the
8x8 blocks of a colour macroblock in place in RAM (at 24bpp, 6-word rows at a
12-word stride); mono output is written as it comes. When a colour picture is
taken in several DMA1 transfers that do not end on a macroblock, leave D1_MADR
alone between them: it already points to the right place inside the
macroblock.<br/>
After a 4bpp or 8bpp decode with an odd number of blocks, the output of the
following decodes is mixed up until the MDEC is reset. At the same mono depth
(tested with following decodes of 6 blocks), each 8x8 block comes out with its
first pixel row from the block before and the other seven rows from the block
after, and in the last place comes the whole block before the last. The first row
of the first block comes from the last block but one of the odd decode, or, after
a single block, from an older decode. In later decodes it comes from the last
block of the decode before. Colour output is mixed up too. Decode an even number of blocks, or reset before the
next command.<br/>
When the CPU reads the output slowly at 4bpp, 8bpp or 24bpp, so that the decoder
has to wait for room, some words can be wrong, and at 4bpp and 8bpp whole
blocks can be missing (up to 3 of 96 seen). DMA1 with a blocksize of 20h words
does not have this problem. Smaller DMA1 blocks with pauses between them gave
wrong words too (8 words at 4bpp, 8 and 10h words at 8bpp, SCPH-5501).<br/>
MDEC(1) takes its parameters 20h words at a time. When their number is a multiple
of 20h (pad with FE00h halfwords), the output ends after the last block, with
Status.bit31 set and the busy bit clear. Otherwise the MDEC also decodes the old
contents of the Data-In FIFO in the place of the missing words: the words sent
20h words earlier, from this command if it is longer than 20h words, otherwise
from an earlier one. The result comes out like real data, with Status.bit31
clear, so take exactly the number of words the command produces.
Example: 5 parameter words holding five 8bpp blocks gave these five blocks,
then 27 more from the old contents of the FIFO. In mono the MDEC then goes idle.
In colour it can stay busy, waiting for the rest of a macroblock (tested with 6
words at 15bpp). Seen on SCPH-1000, SCPH-1001, SCPH-5501, SCPH-7001 and
SCPH-9002.<br/>

#### Timing
The MDEC decodes one 8x8 block per 512 clks at every output depth, so a colour
macroblock takes 3072 clks. The time does not depend on the number of
coefficients or zero runs, on the quantizer scale (0 included), on signed or
bit 15 output, or on the scale table. With 20h-word blocks on DMA0 and DMA1, 32
colour macroblocks at 15bpp take about 98700 clks, and the first 20h words come
out about 1950 clks after the command. A single colour macroblock takes about
3500 clks from the command to its last word.<br/>
DMA0 is asked for the next words only once the input FIFO has drained, and
takes them in bursts of up to 20h words. A DMA0 blocksize of 1 word costs about
17 clks per word, and a long decode then waits on its input.<br/>
FE00h padding costs about 4.7 clks per halfword, before or after the
macroblocks. Padding after the last macroblock is read only once that block has
been decoded. The output is not delayed, the busy bit stays set until all the
padding has been read. A command written after the last parameter, but before the
busy bit is clear, is lost, so
wait for Status.bit29=0 before sending the next one. The parameters sent behind a
lost command can then be taken as commands.<br/>
When DMA1 transfers are spaced out, the decoder keeps running ahead until a
pause of about 1500 clks per macroblock at 15bpp, 1250 at 24bpp, 750 per 20h
words at 8bpp and 1750 per 20h words at 4bpp; longer pauses add to the total
one for one.<br/>



##   MDEC Commands
#### MDEC(1) - Decode Macroblock(s)
```
  31-29 Command (1=decode_macroblock)
  28-27 Data Output Depth  (0=4bit, 1=8bit, 2=24bit, 3=15bit)      ;STAT.26-25
  26    Data Output Signed (0=Unsigned, 1=Signed)                  ;STAT.24
  25    Data Output Bit15  (0=Clear, 1=Set) (for 15bit depth only) ;STAT.23
  24-16 Not used (should be zero)
  15-0  Number of Parameter Words (size of compressed data)
```
This command is followed by one or more Macroblock parameters. Usually, all
macroblocks for the whole image are sent at once.<br/>

#### MDEC(2) - Set Quant Table(s)
```
  31-29 Command (2=set_iqtab)
  28-1  Not used (should be zero)  ;Bit25-28 are copied to STAT.23-26 though
  0     Color   (0=Luminance only, 1=Luminance and Color)
```
The command word is followed by 64 unsigned parameter bytes for the Luminance
Quant Table (used for Y1..Y4), and if Command.Bit0 was set, by another 64
unsigned parameter bytes for the Color Quant Table (used for Cb and Cr). The
entries are in the same (zigzag) order as the coefficients in the compressed
data.<br/>

#### MDEC(3) - Set Scale Table
```
  31-29 Command (3=set_scale)
  28-0  Not used (should be zero)  ;Bit25-28 are copied to STAT.23-26 though
```
The command is followed by 64 signed halfwords with 14bit fractional part. The
values are normally the standard ones listed under set\_scale\_table (based on
the standard JPEG constants). Other values work too: the IDCT is a plain matrix
multiply by whatever table was uploaded, so a modified or even non-orthogonal
matrix changes the output accordingly.<br/>
Always send MDEC(3) before decoding. The matrix has no fixed contents at power-up:
without it, the first decode after switching the console on was flat mid-grey in
some runs, and partly or completely garbage in others. On
the other hand, the Reset bit does not clear the scale matrix nor the quant
tables, so they only need uploading once, not after every reset.<br/>

#### MDEC(0) - No function
This command has no function. Command bits 25-28 are reflected to Status bits
23-26 as usual. Command bits 0-15 are reflected to Status bits 0-15. This is
similar to the "number of parameter words" for MDEC(1), but without the "minus
1" effect, and without actually expecting any parameters.<br/>

#### MDEC(4..7) - Invalid
These commands act identically to MDEC(0).<br/>



##   MDEC Decompression
#### decode\_colored\_macroblock ;MDEC(1) command (at 15bpp or 24bpp depth)
```
  rl_decode_block(Crblk,src,iq_uv)                 ;Cr (low resolution)
  rl_decode_block(Cbblk,src,iq_uv)                 ;Cb (low resolution)
  rl_decode_block(Yblk,src,iq_y), yuv_to_rgb(0,0)  ;Y1 (and upper-left Cr,Cb)
  rl_decode_block(Yblk,src,iq_y), yuv_to_rgb(8,0)  ;Y2 (and upper-right Cr,Cb)
  rl_decode_block(Yblk,src,iq_y), yuv_to_rgb(0,8)  ;Y3 (and lower-left Cr,Cb)
  rl_decode_block(Yblk,src,iq_y), yuv_to_rgb(8,8)  ;Y4 (and lower-right Cr,Cb)
```

#### decode\_monochrome\_macroblock ;MDEC(1) command (at 4bpp or 8bpp depth)
```
  rl_decode_block(Yblk,src,iq_y), y_to_mono        ;Y
```

#### rl\_decode\_block(blk,src,qt)
```
  for i=0 to 63, blk[i]=0, next i   ;initially zerofill all entries (for skip)
 @@skip:
  n=[src], src=src+2, k=0           ;get first entry, init dest addr k=0
  if n=FE00h then @@skip            ;ignore padding (FE00h as first halfword)
  q_scale=(n SHR 10) AND 3Fh        ;contains scale value (not "skip" value)
  val=signed10bit(n AND 3FFh)*qt[k]*2    ;calc first value (without q_scale), in halves
 @@lop:
  if q_scale=0 then val=signed10bit(n AND 3FFh)*4   ;special mode without qt[k]
  if q_scale>0 and val is even and val<>0 then val=val-sgn(val)   ;make it odd (towards zero)
  val=minmax(val,-7FFh,+7FFh)            ;saturate (in halves, ie. to -1023.5 .. +1023.5)
  val=val/2*scalezag[k]                  ;<-- for "fast_idct_core" only (scalezag[zigzag[k]] if q_scale=0)
  if q_scale>0 then blk[zagzig[k]]=val   ;store entry (normal case)
  if q_scale=0 then blk[k]=val           ;store entry (special, no zigzag)
  if k=63 then jump @@done               ;block full, no end code needed
  n=[src], src=src+2                     ;get next entry (or FE00h end code)
  k=k+((n SHR 10) AND 3Fh)+1             ;skip zerofilled entries
  val=(signed10bit(n AND 3FFh)*qt[k]*q_scale) SAR 2  ;calc value for next entry, in halves
  if k<=63 then jump @@lop          ;should end with n=FE00h (that sets k>63)
 @@done:
  idct_core(blk)
  return (with "src" address advanced)
```
The values are counted in halves (one fractional bit). Unless q\_scale is 0, they
are always odd, or 0. For example, AC products (n\*qt\*q\_scale) of 4 to 11 all give
0.5, 12 to 19 give 1.5, and -1 to -8 give -0.5.<br/>
With real\_idct\_core and yuv\_to\_rgb below, this gives exactly the same output as
the hardware: random blocks at 8bpp and 24bpp, with standard and random scale tables,
had no wrong byte on SCPH-1000 and SCPH-5501.<br/>

#### fast\_idct\_core(blk) ;fast "idct\_core" version
Fast code with only 80 multiplications. It works only if the scaletable from
MDEC(3) command contains standard values, which is the case for all known PSX
games. The rounding differs from the hardware, so some pixels are off by one or two.
Larger errors occur in blocks that overflow, because the hardware wraps there.
The results have a fraction: round them, and saturate them to 8bit as in
real\_idct\_core.<br/>
```
  src=blk, dst=temp_buffer
  for pass=0 to 1
    for i=0 to 7
      if src[(1..7)*8+i]=0 then      ;when src[(1..7)*8+i] are all zero:
        dst[i*8+(0..7)]=src[0*8+i]   ;quick fill by src[0*8+i]
      else
        z10=src[0*8+i]+src[4*8+i], z11=src[0*8+i]-src[4*8+i]
        z13=src[2*8+i]+src[6*8+i], z12=src[2*8+i]-src[6*8+i]
        z12=(1.414213562*z12)-z13          ;=sqrt(2)
        tmp0=z10+z13, tmp3=z10-z13, tmp1=z11+z12, tmp2=z11-z12
        z13=src[3*8+i]+src[5*8+i], z10=src[3*8+i]-src[5*8+i]
        z11=src[1*8+i]+src[7*8+i], z12=src[1*8+i]-src[7*8+i]
        z5  =(1.847759065*(z12-z10))       ;=sqrt(2)*scalefactor[2]
        tmp7=z11+z13
        tmp6=(2.613125930*(z10))+z5-tmp7   ;=scalefactor[2]*2
        tmp5=(1.414213562*(z11-z13))-tmp6  ;=sqrt(2)
        tmp4=(1.082392200*(z12))-z5+tmp5   ;=sqrt(2)/scalefactor[2]
        dst[i*8+0]=tmp0+tmp7, dst[i*8+7]=tmp0-tmp7
        dst[i*8+1]=tmp1+tmp6, dst[i*8+6]=tmp1-tmp6
        dst[i*8+2]=tmp2+tmp5, dst[i*8+5]=tmp2-tmp5
        dst[i*8+4]=tmp3+tmp4, dst[i*8+3]=tmp3-tmp4
      endif
    next i
    swap(src,dst)
  next pass
```

#### real\_idct\_core(blk) ;low level "idct\_core" version
Low level code with 1024 multiplications, using the scaletable from the MDEC(3)
command. Computes dst=src\*scaletable, repeated with src/dst exchanged. This
uses normal matrix maths, but with "src" being diagonally mirrored, ie. the
matrices are processed column by column, instead of row by column.<br/>
```
  src=blk, dst=temp_buffer
  for pass=0 to 1
    for x=0 to 7
      for y=0 to 7
        sum=0
        for z=0 to 7
          if pass=0 then sum=sum+(src[y+z*8]*(scaletable[x+z*8] SAR 3)) SAR 7
          if pass=1 then sum=sum+(src[y+z*8]*(scaletable[x+z*8] SAR 4)) SAR 7
        next z
        if pass=0 then dst[x+y*8]=signed13bit(sum SAR 4)
        if pass=1 then dst[x+y*8]=minmax((signed17bit(sum)+80h) SAR 8,-80h,+7Fh)
      next y
    next x
    swap(src,dst)
  next pass
```
Each product is cut before it is added. The second pass uses one bit less of the
scale table than the first. signed13bit and signed17bit drop the upper bits (the
value wraps), only the last step saturates. The result is a signed 8bit value.<br/>

#### yuv\_to\_rgb(xx,yy)
```
  for y=0 to 7
    for x=0 to 7
      R=[Crblk+((x+xx)/2)+((y+yy)/2)*8], B=[Cbblk+((x+xx)/2)+((y+yy)/2)*8]
      Y=[Yblk+(x)+(y)*8]*100h
      G=Y+(((-58h*B) SAR 5) SHL 5)-(B7h*R)   ;-0.344*B, -0.715*R
      R=Y+(167h*R)                           ;1.402*R
      B=Y+(1C6h*B)                           ;1.773*B
      R=MinMax(-80h,7Fh,(signed17bit(R)+80h) SAR 8)   ;round, saturate to signed 8bit
      G=MinMax(-80h,7Fh,(signed17bit(G)+80h) SAR 8)
      B=MinMax(-80h,7Fh,(signed17bit(B)+80h) SAR 8)
      if unsigned then BGR=BGR xor 808080h  ;aka add 128 to the R,G,B values
      dst[(x+xx)+(y+yy)*16]=BGR
    next x
  next y
```
The factors have 8 fractional bits. One of the two products for G loses its lower 5
bits. Cutting the R product instead gives the same result for all values.<br/>

#### y\_to\_mono
```
  for i=0 to 63
    Y=[Yblk+i]
    if unsigned then Y=Y xor 80h  ;aka add 128 to the Y value
    dst[i]=Y
  next i
```
At 4bpp, the 8bit value is rounded to 4 bits, not cut: min(0Fh,(Y+8)/10h) for
unsigned output. At 15bpp, each colour component is rounded from 8 to 5 bits in
the same way, min(1Fh,(c+4)/8) (tested on grey).<br/>

#### set\_iqtab  ;MDEC(2) command
```
  iqtab_core(iq_y,src), src=src+64       ;luminance quant table
  if command_word.bit0=1
    iqtab_core(iq_uv,src), src=src+64    ;color quant table (optional)
  endif
```

<a id="iqtab_coreiqsrc-src-64-unsigned-paramter-bytes"></a>

#### iqtab\_core(iq,src)  ;src = 64 unsigned parameter bytes
```
  for i=0 to 63, iq[i]=src[i], next i
```
Note: For "fast\_idct\_core" one could precalc "iq[i]=src[i]\*scalezag[i]", but
that would conflict with the RLE saturation/rounding steps. Those steps aren't
actually required, though, so a very-fast decoder could omit them.<br/>

#### scalefactor[0..7] = cos((0..7)\*90'/8)  ;for [1..7]: multiplied by sqrt(2)
```
  1.000000000, 1.387039845, 1.306562965, 1.175875602,
  1.000000000, 0.785694958, 0.541196100, 0.275899379
```

#### zigzag[0..63] =
```
  0 ,1 ,5 ,6 ,14,15,27,28,
  2 ,4 ,7 ,13,16,26,29,42,
  3 ,8 ,12,17,25,30,41,43,
  9 ,11,18,24,31,40,44,53,
  10,19,23,32,39,45,52,54,
  20,22,33,38,46,51,55,60,
  21,34,37,47,50,56,59,61,
  35,36,48,49,57,58,62,63
```

<a id="scalezag063-precalulated-factors-for-fast_idct_core"></a>

#### scalezag[0..63] (precalculated factors, for "fast\_idct\_core")
```
  for y=0 to 7
   for x=0 to 7
    scalezag[zigzag[x+y*8]] = scalefactor[x] * scalefactor[y] / 8
   next x
  next y
```

#### zagzig[0..63] (reversed zigzag table)
```
  for i=0 to 63, zagzig[zigzag[i]]=i, next i
```

#### set\_scale\_table:  ;MDEC(3) command
This command defines the IDCT scale matrix, which should be usually/always:<br/>
```
  5A82 5A82 5A82 5A82 5A82 5A82 5A82 5A82
  7D8A 6A6D 471C 18F8 E707 B8E3 9592 8275
  7641 30FB CF04 89BE 89BE CF04 30FB 7641
  6A6D E707 8275 B8E3 471C 7D8A 18F8 9592
  5A82 A57D A57D 5A82 5A82 A57D A57D 5A82
  471C 8275 18F8 6A6D 9592 E707 7D8A B8E3
  30FB 89BE 7641 CF04 CF04 7641 89BE 30FB
  18F8 B8E3 6A6D 8275 7D8A 9592 471C E707
```
Note that the hardware does actually use only the upper 13bit of those 16bit
values (and only the upper 12bit in the second pass). The values are chosen like so,<br/>
```
  +s0  +s0  +s0  +s0  +s0  +s0  +s0  +s0
  +s1  +s3  +s5  +s7  -s7  -s5  -s3  -s1
  +s2  +s6  -s6  -s2  -s2  -s6  +s6  +s2
  +s3  -s7  -s1  -s5  +s5  +s1  +s7  -s3
  +s4  -s4  -s4  +s4  +s4  -s4  -s4  +s4
  +s5  -s1  +s7  +s3  -s3  -s7  +s1  -s5
  +s6  -s2  +s2  -s6  -s6  +s2  -s2  +s6
  +s7  -s5  +s3  -s1  +s1  -s3  +s5  -s7
```
Here, s0..s7 = scalefactor[0..7], multiplied by sqrt(2) (ie. by 1.414), and
multiplied by 4000h (ie. with 14bit fractional part).<br/>



##   MDEC Data Format
#### Colored Macroblocks (16x16 pixels) (in 15bpp or 24bpp depth mode)
Each macroblock consists of six blocks: Two low-resolution blocks with color
information (Cr,Cb) and four full-resolution blocks with luminance (grayscale)
information (Y1,Y2,Y3,Y4). The color blocks are zoomed from 8x8 to 16x16 pixel
size, merged with the luminance blocks, and then converted from YUV to RGB
format.<br/>
```
   .-----.       .-----.       .-----.         .-----.
   |     |       |     |       |Y1|Y2|         |     |
   | Cr  |   +   | Cb  |   +   |--+--|  ---->  | RGB |
   |     |       |     |       |Y3|Y4|         |     |
   '-----'       '-----'       '-----'         '-----'
```
Native PSX files usually contain vertically arranged Macroblocks. This allows,
for example, to send them to the GPU as 16x240 portion. JPEG-style horizontally
arranged Macroblocks would require to send the data in 16x16 pixel portions to
the GPU. Something like 320x16 won't work, since that'd require to wrap from the
bottom of the first macroblock to the top of the next macroblock.<br/>

#### Monochrome Macroblocks (8x8 pixel) (in 4bpp or 8bpp depth mode)
Each macroblock consists of only one block, with luminance (grayscale)
information (Y). The data comes out as such (it isn't converted to RGB).<br/>
```
   .--.         .--.
   |Y |  ---->  |Y |
   '--'         '--'
```
The output is an 8x8 bitmap (not 16x16), so it'd be sent to the GPU as 8x8 pixel
rectangle, or multiple blocks at once as 8x240 pixel rectangle. Since the data
isn't RGB, it should be written to Texture memory. Then it can be forwarded to
the frame buffer in the form of a texture with monochrome 15bit palette with 32
grayscales. Alternately, one could convert the 8bpp image to 24bpp by software.
This would allow to use 256 grayscales.<br/>

#### Blocks (8x8 pixels)
An (uncompressed) block consists of 64 values, representing 8x8 pixels. The
first (upper-left) value is an absolute value (called "DC" value). The remaining
63 values are relative to the DC value (called "AC" values). After decompression
and zig-zag reordering, the data is unfiltered horizontally and vertically. This
is the IDCT conversion: the relative "AC" values are converted to absolute "DC"
values.<br/>

#### .STR Files
PSX Video files usually have the file extension .STR (for "Streaming").<br/>

#### MDEC vs JPEG
The MDEC data format is very similar to the JPEG file format. The main
difference is that JPEG uses Huffman compressed blocks, whilst MDEC uses
Run-Length (RL) compressed blocks.<br/>
The (uncompressed) blocks are the same as in JPEGs, using the same zigzag
ordering, AC to DC conversion, and YUV to RGB conversion. So the MDEC hardware
can be also used to decompress JPEGs, when handling the file header and huffman
decompression by software.<br/>
Some other differences are that MDEC has only 2 fixed-purpose quant tables,
whilst JPEGs can use up to 4 general-purpose quant tables. Also, JPEGs can use
other color resolutions than the 8x8 color info for 16x16 pixels. However, most
standard JPEG files aren't actually using 4 quant tables, nor higher color
resolution.<br/>

#### Run-Length compressed Blocks
Within each block the DCT information and RLE compressed data is stored:<br/>
```
  DCT               ;1 halfword
  RLE,RLE,RLE,etc.  ;0..63 halfwords
  EOB               ;1 halfword
```

#### DCT (1st value)
DCT data has the quantization factor and the Direct Current (DC) reference.<br/>
```
  15-10 Q    Quantization factor (6 bits, unsigned)
  9-0   DC   Direct Current reference (10 bits, signed)
```
Contains the absolute DC value (the upper-left value of the 8x8 block).<br/>

#### RLE (Run length data, for 2nd through 64th value)
```
  15-10 LEN  Number of zero AC values to be inserted (6 bits, unsigned)
  9-0   AC   Relative AC value (10 bits, signed)
```
Example: AC values "000h,000h,123h" would be compressed as "(2 shl 10)+123h".<br/>

#### EOB (End Of Block)
Indicates the end of an 8x8 pixel block, causing the rest of the block to be
padded with zero AC values.<br/>
```
  15-0  End-code (Fixed, FE00h)
```
EOB isn't required if the block was already fully defined (up to and including
blk[63]). However, most games seem to append EOB to all blocks. In case of fully
defined blocks, it's just acting as dummy/padding value.<br/>

#### Dummy halfwords
Data is sent in units of words, or, when using DMA, even in units of 32 words.
This makes it necessary to send some dummy halfwords, unless the compressed data
size happens to match up the transfer unit. The value FE00h can be used as dummy
value: When FE00h appears at the beginning of a new block, or after the end of
block, then it is simply ignored by the hardware. If it occurs elsewhere, then
it acts as EOB end code, as described above.<br/>
