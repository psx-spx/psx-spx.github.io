#   Namco GunCon
#### GunCon Cinch-based Lightguns (Namco)
```
  __Halfword 0 (Controller Info)___________________
  0-15  Controller Info  (5A63h=Namco Lightgun; GunCon/Cinch Type)
  __Halfword 1 (Buttons)___________________________
  0-2   Not used              (All bits always 1)
  3     Button A (Left Side)  (0=Pressed, 1=Released) ;aka Joypad Start
  4-12  Not used              (All bits always 1)
  13    Trigger Button        (0=Pressed, 1=Released) ;aka Joypad O-Button
  14    Button B (Right Side) (0=Pressed, 1=Released) ;aka Joypad X-Button
  15    Not used              (All bits always 1)
  __Halfword 2 (X)_________________________________
  0-15  8MHz clks since HSYNC (01h=Error, or 04Dh..1CDh)
  __Halfword 3 (Y)_________________________________
  0-15  Scanlines since VSYNC (05h/0Ah=Error, PAL=20h..127h, NTSC=19h..F8h)
```
Caution: The gun should be read only shortly after the beginning of VBLANK.<br/>
The gun answers only to command 42h. To any other command it sends its ID byte 63h
without /ACK, and then nothing more.<br/>

#### Error/Busy Codes
Coordinates X=0001h, Y=0005h indicate "unexpected light":<br/>
```
  ERROR: Sensed light during VSYNC (eg. from a Bulb or Sunlight).
```
Coordinates X=0001h, Y=000Ah indicate "no light", this can mean either:<br/>
```
  ERROR: no light sensed at all (not aimed at screen, or screen too dark).
  BUSY: no light sensed yet (when trying to read gun during rendering).
```
To avoid the BUSY error, one should read the gun shortly after the beginning of VBLANK
(ie. AFTER rendering, but still BEFORE vsync). Doing that isn't as simple as
one might think.<br/>
On an NTSC console, time between VBLANK and VSYNC is around 30000 cpu clks.
Reading the lightgun (or analog joypads) takes around 15000 cpu clks. So,
reading two controllers within that timeframe may be problematic, and reading
up to eight controllers via multitaps would be absolutely impossible. As a
workaround, one may arrange the read-order to read lightguns at VBLANK, and
joypads at a later time. If more than one lightgun is connected, then one may
need to restrict reading to only one (or maybe: max two) guns per frame.<br/>

Without a video signal on the cinch plug, X and Y are neither of the two codes:
they hold whatever the gun's memory had at power-up (for example 9078h/6823h, or
0001h/0824h) and don't change. So, a program should check if both are in range,
and not only if X is 0001h.<br/>

#### Minimum Brightness
Below are some average minimum brightness values. The gun may be unable to
return position data near/below those limits. Coordinates close to the left
screen border are most fragile. The exact limits may vary from gun to gun, and
will also depend on the TV Set's brightness setting.<br/>
```
  666666h Minimum Gray
  770000h Minimum Blue
  007700h Minimum Green
  000099h Minimum Red
```
The gun also works with mixed colors. For example, white bold text on black
background works without errors, but the returned coordinates are a bit "jumpy"
in that case. The gun then returns the position of the closest white
pixels.<br/>
BUG: On a plain RED screen, aiming at Y\>=00F0h, the gun randomly returns
either Y, or Y-80h. That error occurs in about every 2nd frame, ie. at 50%
chance. It is unknown what causes that effect.<br/>

#### Coordinates
The coordinates are updated in all frames. In contrast, some lightguns update
them only when pulling the trigger.<br/>
The absolute min/max coordinates may vary from TV set to TV set (some may show
a few more pixels than others). The relation of the gun's Screen Coordinates to
VRAM Coordinates depends on where the VRAM is located on the screen, ie. on the
game's GP1(06h) and GP1(07h) settings.<br/>
Vertical coordinates are counted in scanlines (ie. equal to pixels). Horizontal
coordinates are counted in 8MHz units, which would equal a resolution of 385
pixels. That can be, for example, converted to 320 pixel resolution as
X=X\*320/385.<br/>

#### Misinformation (from bugged homebrew source code)
```
  __Halfword 2 (X)_________________________________
  0-7   X-Coordinate  (actual: see X-Offset)             ;\with unspecified
  8-15  X-Offset      (00h: X=X-80, Nonzero: X=X-80+220) ;/dotclock?
  __Halfword 3 (Y)_________________________________
  0-7   Y-Coordinate  (actual: Y=Y-25) (but then, max is only 230, not 263 ?)
  8-15  Pad ID        (uh, what id?) (reportedly too dark/bright error flag?)
```

#### Namco Lightgun Drawing
```
           _-_______________________--_
  ----->  |    namco            \\\\   \    Namco G-Con 45 (light gray) (cinch)
  sensor   |............ .. .....\\\\...|_
          |_ :          :..   _____      _\
            |  O        :__../  )))|    (
             \__________/  |_\____/|     \
               :               :   |      |
               :               :   |      |  NPC-103
         A-Button (Left)   Trigger |      |  SLPH-00034/SLEH-0007/SLUH-00035
         B-Button (Right)          |______|
```

#### See also
[Component List and Chipset Pin-Outs for Namco Lightgun, NPC-103](../../../pinouts/component-list-and-chipset-pin-outs-for-namco-lightgun-npc-103.md#component-list-and-chipset-pin-outs-for-namco-lightgun-npc-103)<br/>
