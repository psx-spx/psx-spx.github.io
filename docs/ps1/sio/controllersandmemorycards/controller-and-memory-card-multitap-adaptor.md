#   Controller and Memory Card Multitap Adaptor
#### SCPH-1070 (Multitap)
The Multitap is an external adaptor that allows to connect 4 controllers, and 4
memory cards to one controller port. When using two adaptors (one on each
slot), up to 8 controllers and 8 memory cards can be used.<br/>

#### Multitap Controller Access
Normally joypad reading is done by sending these bytes to the pad:<br/>
```
  01 42 00 00 ..   ;normal read
```
And with the multitap, there are even two different ways to access extra
pads:<br/>
```
  01 42 01 00 ..   ;method 1: receive special ID and data from ALL four pads
  0n 42 00 00 ..   ;method 2: receive data from pad number "n" (1..4)
```
The first method seems to be the more commonly used one. Its special ID is also
good for detecting the multitap. See below for details.<br/>
The second method works more like "normal" reads. Among other things, it allows
transferring more than 4 halfwords per slot. It is unknown if any existing
games use that feature.<br/>
The IRQ10 signal (for Konami Lightguns) is simply wired to all four slots via
small resistors. There is no special logic for activating/deactivating the IRQ
on certain slots.<br/>

#### Multitap Controller Access, Method 1 Details
The LONG response below is activated by sending "01h" as third command byte.
That byte does NOT affect the current response. Instead, it requests that the
NEXT command returns special data, as so:<br/>
```
  Halfword 0      --> Controller ID for MultiTap (5A80h=Multitap)
  Halfword 1..4   --> Player A (Controller ID, Buttons, Analog Inputs, if any)
  Halfword 5..8   --> Player B (Controller ID, Buttons, Analog Inputs, if any)
  Halfword 9..12  --> Player C (Controller ID, Buttons, Analog Inputs, if any)
  Halfword 13..16 --> Player D (Controller ID, Buttons, Analog Inputs, if any)
```
With this method, the Multitap always sends 4 halfwords per slot. Devices that
use less than 4 halfwords, like Digital Joypads and Mice, are padded with FFFFh
values. For empty slots, all 4 halfwords are padded with FFFFh.<br/>
Sending the request is possible ONLY if there is a controller in Slot A. If
controller Slot A is empty, then the Slot A access aborts after the FIRST byte,
and it's thus impossible to send the request in the THIRD byte.<br/>
The request can also be sent in the THIRD byte of a LONG access, and again
takes effect on the next access. Whether a LONG response that follows another
LONG response is valid depends on the byte sent at the start of the slots'
4-halfword blocks in that previous access (the position of the controller
command byte in a normal read). The table is for the same byte in all four blocks,
see below for different bytes:<br/>
```
  Previous access had REQ=0 and returned Slot A data ------------> returns Slot A data
  Previous access had REQ=0 and returned Slot A-D data/garbage --> returns Slot A data
  Previous access had REQ=1 and returned Slot A data ------------> returns Slot A-D data
  Previous access had REQ=1, returned Slot A-D data, 42h sent ---> returns Slot A-D data
  Previous access had REQ=1, returned Slot A-D data, 00h sent ---> returns garbage
  Previous access had REQ=1 and returned garbage ----------------> returns garbage
```
In practice:<br/>
Toggling REQ on/off after each command: Returns responses toggling between
normal Slot A data and long Slot A+B+C+D data.<br/>
Sending REQ=1 in ALL commands, with 42h at the start of each slot block: Returns
long Slot A+B+C+D data every time (after the first access).<br/>
Sending REQ=1 in ALL commands, with 00h at the start of each slot block: Returns
long Slot A+B+C+D data once, then garbage on every access; an access with
REQ=0 still returns garbage, and the one after it returns Slot A data.<br/>
Garbage response means that the multitap returns only four useful bytes:
Hiz,80h,5Ah,LSB. These are the leading HighZ byte, the 5A80h Multitap ID, and
the LSB of the Slot A controller ID. The multitap does not acknowledge the
fourth byte. If the console keeps sending anyway, the remaining bytes read FFh
and are acknowledged again.<br/>
With Slots B-D empty, only the byte for Slot A matters: with 42h there, the next
long response is valid, no matter what is sent for Slots B-D (tested with 00h, 01h,
42h, 43h, FFh). With other values it is garbage (tested with 00h, 01h, 40h, 43h,
4Dh, FFh); with 00h for Slot A, sending 42h for Slots B-D doesn't help. These
rules were checked with a controller in Slot A only;
the effect of the bytes for Slots B-D with controllers in these slots is
unknown.<br/>

#### Multitap Memory Card Access
Normally memory card access is done by sending these bytes to the card:<br/>
```
  81 xx .. ..      ;normal access
```
And with the multitap, memory cards can be accessed as so:<br/>
```
  8n xx .. ..      ;access memory card in slot "n" (1..4)
```
Silent Hill does it this way. However, it doesn't actually work in that game.
Probably the developer has just linked in the multitap library, without
actually supporting the multitap at higher program levels.<br/>

#### Multitap Games
```
  Bomberman / Bomberman Party Edition (requires Multitap on Port 2 instead of 1)
  Bomberman World
  Breakout: Off the Wall Fun
  Circuit Breakers
  Crash Team Racing
  FIFA series soccer games
  Frogger
  Hot Shots Golf 2 & 3
  Jigsaw Island: Japan Graffiti / Jigsaw Madness (requires Multitap on Port 2 instead of 1)
  NBA Live (any year) (up to 8 players with two multitaps)
  Need For Speed 3
  Need For Speed 5
  Poy Poy (4 players hitting each other with rocks and trees)
  Running Wild
  S.C.A.R.S. (requires Multitap on Port 2 instead of 1)
  Zen Nippon Pro Wrestling: Ouja no Tamashii (requires Multitap on Port 2 instead of 1)
```
Most Multitap games supporting up to 4 or 5 controllers require the device to
be plugged into Port 1. A small number of games require it to be plugged into
Port 2 instead.<br/>

#### Multitap Versions
```
                   .------.
   SCPH-1070       |      |        SCPH-111
   (gray case)     |      |        (white case)
   (for PSX)       |    D |        (for PSone)
                   |      |                   .----------------.
        cable      |      |        cable     .'   D        C   '.
            ''--.. |    C |         '''--..__|                  |
                  \|      |                  |                  |
  .----------------'      |                  '.   A        B   .'
  |                       |                   '----------------'
  |                       |
  |    A        B        /
  '---------------------'
```
The cable connects to one of the PSX controller ports (which also carries the
memory card signals). The PSX memory card port is left unused (and is blocked
by a small edge on the Multitap's plug).<br/>

#### MultiTap Parsed Controller IDs
Halfword 0 is parsed (by the BIOS) as usual, ie. the LSB is moved to MSB, and
LSB is replaced by status byte. So ID 5A80h becomes 8000h=Multitap/okay, or
xxFFh=bad.<br/>
Halfwords 1,5,9,13 are NOT parsed, neither by the BIOS nor by the Multitap
hardware. Sony's libtap does parse them, and returns a status byte and an ID byte
for each of the four slots. For example, 5A41h becomes 4100h=DigitalPad/okay. A
nonzero status byte means bad.<br/>

#### Power Supply
The Multitap is powered by the PSX controller port. Sony's libpad limits the
rumble motors of all controllers together, see
[Vibration/Rumble Control](controllers-vibration-rumble-control.md#vibrationrumble-control).
It is unknown if there are any other power supply restrictions. Up to eight
controllers and eight cards may come close to some limits. However, the
Multitap hardware itself doesn't do much to restrict the supply. +3.5V is
passed through something, maybe some fuse, loop, or 1 ohm resistor or so. +7.5V
is passed without any restrictions.<br/>

#### PS2 multitap
Sony made a multitap adapter for the PS2, however it is not compatible with the
PS1 as it plugs into both the controller and memory card ports (which are not
wired in parallel on the PS2). The protocol is also different: rather than
modifying packets it seems to act as a mostly-passive port multiplexer,
accepting switching commands with address 21h. Unknown if the PS2 multitap is
backwards compatible with the SCPH-1070 protocol.<br/>

#### See also
[Component List and Chipset Pin-Outs for Multitap, SCPH-1070](../../pinouts/component-list-and-chipset-pin-outs-for-multitap-scph-1070.md#component-list-and-chipset-pin-outs-for-multitap-scph-1070)<br/>
