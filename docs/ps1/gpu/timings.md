#   Timings
#### Nominal Video Clock

```
  NTSC video clock = 53.693175 MHz
  PAL video clock  = 53.203425 MHz
```
Consoles will always use the video clock for their region, regardless of the GPU
being configured in NTSC or PAL output mode, because an NTSC console lacks a PAL
reference clock and vice versa. Without modifications for an additional
oscillator for the other region, consoles may experience drift over time when
playing content from a different video region. See vertical refresh rates below.

#### Vertical Video Timings
```
  263 scanlines per field for NTSC non-interlaced
  262.5 scanlines per field for NTSC interlaced

  314 scanlines per field for PAL non-interlaced
  312.5 scanlines per field for PAL interlaced
```
In interlaced mode the fields alternate: 263 and 262 scanlines in NTSC, 313
and 312 in PAL. With an even GP1(05h) Y, GP1.R.31 reads 1 during the displayed
lines of the long field (263 or 313) and 0 throughout the short one; see
[Bits 13 and 31 in 480-line interlaced mode](status-register.md#bits-13-and-31-in-480-line-interlaced-mode).<br/>
Horizontal blanking and vertical blanking signals occur on the video output side
as expected for NTSC/PAL signals. These are not necessarily the same as the
timer/interrupt HBLANK and VBLANK.

#### Vertical Refresh Rates
```
  NTSC mode on NTSC video clock
  Interlaced:     59.940 Hz
  Non-interlaced: 59.826 Hz

  PAL mode on PAL video clock
  Interlaced:     50.000 Hz
  Non-interlaced: 49.761 Hz

  NTSC mode on PAL video clock
  Interlaced:     59.393 Hz
  Non-interlaced: 59.280 Hz

  PAL mode on NTSC video clock
  Interlaced:     50.460 Hz
  Non-interlaced: 50.219 Hz
```
For emulation purposes, it's recommended to use an NTSC video clock when running
NTSC content (or in NTSC mode) and a PAL clock when running PAL content (or in
PAL mode).

TODO: Derivations for vertical refresh rates; horizontal timing notes

**Nocash's original GPU Timings notes:**
#### Video Clock
The PSone/PAL video clock is the cpu clock multiplied by 11/7.<br/>
```
  CPU Clock   =  33.868800MHz (44100Hz*300h)
  Video Clock =  53.222400MHz (44100Hz*300h*11/7)
```
For other PSX/PSone PAL/NTSC variants, see:<br/>
[CLK Pinouts](../pinouts/clk-pinouts.md#clk-pinouts)<br/>

#### Vertical Timings
```
  PAL:  314 scanlines per frame (13Ah)
  NTSC: 263 scanlines per frame (107h)
```
Timer1 can use the hblank signal as input, allowing it to count scanlines. The
exception is a GP1(06h) range that is empty or has an edge past the end of the
scanline. With X1 past the end of the scanline, hblank never ends. Otherwise, with
X1=X2 (0 pixels width) or X2 past the end of the scanline, there is no hblank at all.
Timer1 counts no hblanks in either case, while vblank goes on as usual (measured in
NTSC mode). The hblank signal is generated even during vertical
blanking/retrace.<br/>

#### Horizontal Timings
```
  PAL:  3405 video cycles per scanline
  NTSC: 3412.5 video cycles per scanline (average)
```
On the same console, a PAL-mode scanline is 0.997802 times as long as an
NTSC-mode scanline (3405/3412.5). This holds on NTSC and PAL consoles alike,
since both modes run from the console's own video clock. In CPU cycles that is
2152.5 per scanline in NTSC mode on an NTSC console, 2147.8 in PAL mode on an
NTSC console, and 2167.5 / 2172.3 in PAL / NTSC mode on a PAL console, which
matches the nominal video clocks at the top of this page to within crystal
tolerance.<br/>
On at least one SCPH-1001, selecting PAL mode stops the video timing
altogether: hblank, dotclock and vblank stop until NTSC mode is selected
again. SCPH-1000 and SCPH-5501 consoles run PAL mode normally.<br/>
Dotclocks, with the 53.2224 MHz video clock above (an NTSC console's are 0.9%
higher, except the GunCon's own 8 MHz clock):<br/>
```
  PSX.256-pix Dotclock =  5.322240MHz (44100Hz*300h*11/7/10)
  PSX.320-pix Dotclock =  6.652800MHz (44100Hz*300h*11/7/8)
  PSX.368-pix Dotclock =  7.603200MHz (44100Hz*300h*11/7/7)
  PSX.512-pix Dotclock = 10.644480MHz (44100Hz*300h*11/7/5)
  PSX.640-pix Dotclock = 13.305600MHz (44100Hz*300h*11/7/4)
  Namco GunCon 385-pix =  8.000000MHz (from 8.00MHz on lightgun PCB)
```
Dots per scanline are, depending on horizontal resolution, and on PAL/NTSC:<br/>
```
  320pix/PAL: 3405/8  = 425.625 dots    320pix/NTSC: 3412.5/8  = 426.5625 dots
  640pix/PAL: 3405/4  = 851.25 dots     640pix/NTSC: 3412.5/4  = 853.125 dots
  256pix/PAL: 3405/10 = 340.5 dots      256pix/NTSC: 3412.5/10 = 341.25 dots
  512pix/PAL: 3405/5  = 681 dots        512pix/NTSC: 3412.5/5  = 682.5 dots
  368pix/PAL: 3405/7  = 486.4286 dots   368pix/NTSC: 3412.5/7  = 487.5 dots
```
Timer0 can use the dotclock as input. However, the Timer0 input "ignores" the
fractional portions. In most cases, the values are rounded down, ie. with 340.5
dots/line, the timer increments only 340 times/line. The only value that is
rounded up is 425.625 dots/line, which counts 426. For example, due to the
rounding, the timer isn't running exactly twice as fast in 512pix/PAL mode as in
256pix/PAL mode. The dotclock signal is generated even during
horizontal/vertical blanking/retrace.<br/>
Counted with Timer0 on the dotclock and Timer1 on hblank over whole fields, the
timer advances by the same whole number on every scanline:<br/>
```
  Width     256   320   368   512   640
  NTSC      341   426   487   682   853
  PAL       340   426   486   681   851
```
These counts are the same on NTSC and PAL video clocks, and 320 pixels in
interlaced mode also counts 426 in both modes.<br/>

#### Frame Rates
With the 53.2224 MHz video clock above (an NTSC console runs NTSC mode at 59.826
Hz, see [Vertical Refresh Rates](#vertical-refresh-rates)):<br/>
```
  PAL:  53.222400MHz/314/3405   = ca. 49.78 Hz (ie. almost 50Hz)
  NTSC: 53.222400MHz/263/3412.5 = ca. 59.30 Hz (ie. almost 60Hz)
```

#### Note
Above values include "hidden" dots and scanlines (during horizontal and
vertical blanking/retrace).<br/>
