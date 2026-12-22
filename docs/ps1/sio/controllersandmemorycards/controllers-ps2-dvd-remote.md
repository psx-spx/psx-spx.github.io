#   PS2 DVD Remote
An accessory released by Sony for the PS2, consisting of an infrared remote
control and a receiver dongle that plugs into a controller port. The remote
features all standard controller buttons (including L3/R3) as well as additional
controls for the PS2's DVD player.<br/>
The receiver behaves very differently from any other known device: it does not
respond to any command until a button on the remote is pressed. When a valid IR
code is received it will start accepting commands for about 2000-2500 ms, then
become unresponsive again. It will initially behave as two different devices,
one with address 01h acting like a standard digital controller and the other
with address 61h exposing IR codes as received from the remote.<br/>
All transfers to address 61h are 7 bytes long. The PS2 IOP remote driver (rmman)
names the commands 04h=poll, 06h=init, and 0Fh=find. It keeps state for up to
4 slots per port, but never sends the slot number, so a receiver behind a Multi
Tap is not actually addressed.<br/>

#### Command 04h - IR poll (and disable controller mode)
```
  Send Reply Comment
  61h  N/A   IR receiver address
  04h  12h   Receive ID bits 0-7, send command byte
  00h  5Ah   Receive ID bits 8-15
  00h  len   Receive code length (20 for DVD remote, 0 if no button is pressed)
  00h  code  Receive code bits 16-23
  00h  code  Receive code bits 8-15
  00h  code  Receive code bits 0-7
```
Returns the IR code of the currently pressed button and its length in bits, or
000000h if no button is pressed (and the receiver is still responding to
commands). Received codes seem to "stick around" for some time even after the
button has been released. When a button is held down, the remote resends its
code every 45 ms. So the receiver presumably keeps returning the same code for
about 50 ms as a debouncing measure.<br/>
The code is returned LSB first and MSB aligned, i.e. it should be right-shifted
by (24 - len) bits to obtain the "raw" code as sent by the remote. For
instance:<br/>
```
  Code sent by remote (first bit after preamble to last bit):
    0000 0000 1011 1001 0010
  Code sent by remote (MSB to LSB):
    0100 1001 1101 0000 0000
  Data returned by receiver:
    code[16:23] = 01001001
    code[8:15]  = 11010000
    code[0:7]   = 0000xxxx ; xxxx = (24 - len) bits of padding (all zeroes)
  Reassembled MSB-aligned code (MSB to LSB):
    0100 1001 1101 0000 0000 xxxx
```
The receiver will stop acting like a digital controller and replying to address
01h after this command is sent for the first time. Command 06h can be used to
restore controller functionality (see below). It is unknown if there is also a
watchdog to automatically restore controller mode if no IR poll commands are
issued.<br/>

#### Command 06h - Init (set power mode)
```
  Send Reply Comment
  61h  N/A   IR receiver address
  06h  12h   Receive ID bits 0-7, send command byte 1
  MODE 5Ah   Receive ID bits 8-15, send power mode
  00h  ?     Receive unknown data, send padding
  00h  ?
  00h  ?
  00h  ?
```
The third byte is the driver's "power mode". The driver sends 00h when a game
opens the port (enabling remote mode), and 03h when it closes the port
(re-enabling controller mode). Other values are not used by the driver.<br/>

#### Command 0Fh - Find
```
  Send Reply Comment
  61h  N/A   IR receiver address
  0Fh  ID    Receive ID bits 0-7, send command byte
  00h  ?     Receive unknown data, send padding
  00h  ?
  00h  ?
  00h  ?
  00h  ?
```
The receiver keeps pulling /ACK low for this command. The driver checks the ID
byte (the reply to the 0Fh byte):<br/>
```
  12h       Receiver present and ready
  1Fh       Receiver present but not initialized (driver sends 06h right away)
  Other     No receiver
```

#### Driver timing
The driver polls with command 04h once per vblank. When no receiver answers, it
retries command 0Fh every 11th vblank. After 10 consecutive failed polls or
inits it goes back to probing with command 0Fh. A transfer counts as successful
if it completed without an /ACK timeout. This fits the receiver being
unresponsive until a button is pressed.<br/>

#### IR code format
The DVD remote always emits 20-bit IR codes. The receiver does return the length
of the code, but it's unclear if it can receive codes with lengths other than 20
bits.<br/>
All non-controller buttons on the remote are arranged in an 8x16 button matrix,
shown below (transposed for readability):<br/>

| Col | Row 0  | Row 1    | Row 2  | Row 3    | Row 4 | Row 5   | Row 6    | Row 7 |
| --: | :----- | :------- | :----- | :------- | :---- | :------ | :------- | :---- |
|   0 | 1      |          |        | Previous |       |         | Slow <<  |       |
|   1 | 2      |          |        | Next     |       |         | Slow >>  |       |
|   2 | 3      |          |        | Play     |       |         |          |       |
|   3 | 4      |          |        | Scan <<  |       |         | Subtitle |       |
|   4 | 5      |          |        | Scan >>  |       | Display | Audio    |       |
|   5 | 6      |          |        | Shuffle  |       |         | Angle    |       |
|   6 | 7      |          |        |          |       |         |          |       |
|   7 | 8      |          |        |          |       |         |          |       |
|   8 | 9      |          | Time   | Stop     |       |         |          |       |
|   9 | 0      |          |        | Pause    |       |         |          | Up    |
|  10 |        | Title    | A<->B  |          |       |         |          | Down  |
|  11 | Enter  | DVD Menu |        |          |       |         |          | Left  |
|  12 |        |          | Repeat |          |       |         |          | Right |
|  13 |        |          |        |          |       |         |          |       |
|  14 | Return |          |        |          |       |         |          |       |
|  15 | Clear  | Program  |        |          |       |         |          |       |

Each button in the matrix is assigned a code as follows:<br/>
```
  code = 49D00h OR (row << 4) OR (column) ; sent LSB first

  ; where row = 0..7, column = 0..15
```
Controller buttons are handled separately and assigned different codes:<br/>
```
  code = DAD50h OR (id) ; sent LSB first

  ; where id = 0..15, index of the bit that would normally represent the button
  ; in the bitfield returned by a controller poll command
  ; (i.e. 0=Select, 1=L3, 2=R3, 3=Start, 4=Up, 5=Right, etc.)
```
Arrow buttons are a special case, as they are controller buttons but also have
matrix codes assigned. For those the remote alternates between both codes (see
below).<br/>

#### Low-level IR protocol
The remote emits IR pulses modulated with a 38 kHz carrier, as most remotes do.
Codes are sent as a 2460 µs "preamble" pulse followed by 20 data pulses, each of
which can be either 1250 µs (if the respective bit is 1) or 650 µs (if the
respective bit is 0) long. After each pulse including the preamble, the remote
waits 530 µs before sending the next pulse.<br/>
Every code is always sent at least 3 times in a row, approximately every 45 ms.
If the button is held down, it is repeated more than 3 times, but the total is
not necessarily a multiple of 3. For arrow buttons the matrix code is sent 3
times first,
then the respective controller button code is sent 3 times. The sequence then
repeats until the button is released. In this case, the total number of codes
sent is always a multiple of 6.<br/>

#### Built-in IR receivers
In later PS2 models, Sony integrated the IR receiver into the console. The
driver for these consoles (rmman2) does not use the controller port at all; it
reads the remote through the CDVD mechacon via S-command 1Eh (and 20h). The PSX
DESR version reads it through its DVR subsystem.<br/>
There is a second revision of the DVD remote with power and eject buttons, meant
to be used with the PS2 models that have a built-in receiver. However, it seems
to be incompatible with the older receiver dongle.<br/>
