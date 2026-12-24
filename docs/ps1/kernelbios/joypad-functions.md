#   Joypad Functions
#### Pad Input
Joypads should be initialized via InitPAD2(buf1,22h,buf2,22h), and StartPAD2().
The main program can read the pad data from the buf1/buf2 addresses (including
Status, ID1, button states, and any kind of analogue inputs). For more info on
ID1, Buttons and analogue inputs, see<br/>
[Controllers and Memory Cards](../sio/controllersandmemorycards/index.md)<br/>
Note: The BIOS doesn't include any functions for sending custom data to the
pads (such as for controlling rumble motors).<br/>

#### B(12h) - InitPAD2(buf1, siz1, buf2, siz2)
`void InitPAD2(void *buf1, size_t siz1, void *buf2, size_t siz2);`<br/>
Memorizes the desired buf1/buf2 addresses, and zerofills the buffers by using
the siz1/siz2 buffer size values (which should be 22h bytes each). It also does
some initialization on the PadCardIrq element, but doesn't enqueue it. That must
be done by a following call to StartPAD2.<br/>
The function also sets the "pad\_enable\_flag". That flag can be also
set/cleared via InitCARD2(pad\_enable), where it selects if the Pads are kept
handled together with Memory Cards.<br/>
buf1/buf2 have the following format:<br/>
```
  00h      Status (00h=okay, FFh=timeout/wrong ID2)
  01h      ID1    (eg. 41h=digital_pad, 73h=analogue_pad, 12h=mouse, etc.)
  02h..21h Data   (max 16 halfwords, depending on lower 4bit of ID1)
```
Note: InitPAD2 initially zerofills the buffers. So, until the first IRQ is
processed, the initial status is 00h=okay, with buttons=0000h (all buttons
pressed). To fix that situation, change the two status bytes to FFh after
calling InitPAD2 (or alternately, reject ID1=00h).<br/>
Once the PadCardIrq is enqueued via StartPAD2, and while "pad\_enable\_flag" is
set, the data for both Pad1 and Pad2 is read on Vblank interrupts, and stored in
the buffers. The IRQ handler stores up to 22h bytes in the buffer, regardless of
the siz1/siz2 values. For example, a Multitap adaptor uses all 22h bytes.<br/>

#### B(13h) - StartPAD2()
`void StartPAD2(void);`<br/>
Should be used after InitPAD2. Enqueues the PadCardIrq handler, and does
additionally initialize some flags.<br/>

#### B(14h) - StopPAD2()
`void StopPAD2(void);`<br/>
Dequeues the PadCardIrq handler. Note that this handler is also used for memory
cards, so it'll "stop" cards, too: A memory card command (eg. \_card\_info) does
then stay busy until StartCARD2 is called.<br/>

#### B(15h) - PAD\_init2(type, button\_dest, unused, unused)
`int PAD_init2(uint32_t type, uint32_t *button_dest, int unused1, int unused2);`<br/>
This function is very restrictive, don't use it. The function fails unless type
is 20000000h or 20000001h (the type value has no other function). The function
uses "buf1/buf2" addresses that are located somewhere "hidden" within the BIOS
variables region. The only way to read from those internal buffers is to use the
"PAD_dr()" function.<br/>
The function FFh-fills buf1/buf2, for an unknown reason. It then calls
InitPAD2(buf1,22h,buf2,22h), which immediately 00h-fills the previously
FFh-filled buffers, and then calls StartPAD2().<br/>
Finally, it memorizes the "button\_dest" address (see PAD_dr() for details on
that value). The two unused parameters have no function. However, they are
internally written back to the stack locations reserved for parameter 2 and 3,
ie. at [SP+08h] and [SP+0Ch] on the caller's stack. So the function MUST be
called with all four parameters allocated on stack. Return value is 2 (or 0 if
type was not accepted).<br/>

#### B(16h) - PAD\_dr()
`uint32_t PAD_dr(void);`<br/>
This function uses the internal "buf1/buf2" values from "PAD_init2" and the
"button\_dest" value that was passed to that function.<br/>
If "button\_dest" is non-zero, then this function is automatically called by the
PadCardIrq handler, and stores its return value at [button\_dest] (where it may
be read by the main program). If "button\_dest" is zero, then it isn't called
automatically, but it can be called manually (with return value in R2). However,
it additionally writes the return value to [button\_dest], ie. to [00000000h] in
this case, destroying that memory location.<br/>
The return value itself is useless: The lower 16bit contain the pad1 buttons,
the upper 16bit the pad2 buttons. Both values have reversed byte-order (ie. the
first button byte in upper 8bit).<br/>
The function works only with controller IDs 41h (digital joypad) and 23h
(neGcon). For ID=23h, the halfword is ORed with 07C7h, and is then combined with
the 2nd and 3rd of the four analogue inputs: bit6 is cleared if the 2nd one
(button I) is greater than 10h, and bit7 is cleared if the 3rd one (button II) is
greater than 10h. For ID=41h the
data is left intact. Any other ID values, or disconnected joypads, cause the
halfword to be set to FFFFh (same as when no buttons are pressed). That includes
newer analogue pads, unless they are switched to "digital" mode.<br/>
