#   Controller and Memory Card Overview
Controllers and memory cards connect to the console using a serial protocol and
are accessed through SIO0 registers:<br/>
[Serial Interfaces (SIO)](../serialinterfacessio.md)<br/>
The protocol used is similar to standard SPI, with no start/stop bytes and no
parity (even though SIO0 has support for it). Unlike typical SPI, only one byte
is transferred at a time and a separate wire (/ACK) is used by the device to
signal the PS1 that it is ready to exchange the next byte. For more details see:<br/>
[Controller and Memory Card Signals](controller-and-memory-card-signals.md#controller-and-memory-card-signals)<br/>

#### Device addressing
Each controller port and its respective memory card slot are wired in parallel,
and the /CSn signals select both the controller and the memory card when
asserted. This selection is narrowed down through a simple addressing scheme,
where the first byte sent by the console after asserting /CSn is the address of
the device that shall reply. All devices must keep the DAT line idle before
receiving this byte. Once the address is sent, the device that was addressed
shall pull /ACK low to signal its presence and start exchanging bytes.<br/>
The following addresses are known to be used:<br/>

| Device                               | Address |
| :----------------------------------- | ------: |
| Standard controller                  |   `01h` |
| Yaroze Access Card                   |   `21h` |
| PS2 multitap (incompatible with PS1) |   `21h` |
| PS2 DVD remote receiver              |   `61h` |
| Memory card                          |   `81h` |

#### DSR (/ACK) Controller and Memory Card - Byte Received Interrupt
Gets set after receiving a data byte, but only if an /ACK has been received
from the peripheral. There is no IRQ if the peripheral fails to send an /ACK,
or if there's no peripheral connected at all.<br/>
```
  Actually, DSR means "more-data-request",
  accordingly, it does NOT get triggered after receiving the LAST byte.
```
I\_STAT.7 is edge triggered. That means it can be acknowledged while
SIO0\_STAT.9 is still set. However, SIO0\_STAT.9 is NOT edge triggered. It
CANNOT be acknowledged while the external /IRQ input is still low: one must
first wait until SIO0\_STAT.7=0, and then set SIO0\_CTRL.4=1. This is
apparently a hardware glitch. The LOW duration is circa 46 to 155 clock cycles,
depending on the device.<br/>

#### /IRQ10 (/IRQ) Controller - Lightpen Interrupt
Pin 8 on Controller Port. Routed directly to the Interrupt Controller (at
1F80107xh). There are no status/enable bits in the SIO0 registers (at
1F80104xh).<br/>

#### Plugging and Unplugging Cautions
During plugging and unplugging, the Serial Data line may be dragged LOW for a
moment. This may also affect other connected devices, because the same Data
line is shared for all controllers and memory cards. For example, connecting a
joypad in slot 1 may corrupt memory card accesses in slot 2.<br/>
Moreover, the Sony Mouse powers up with /ACK=LOW, and stays stuck in that state
until it is accessed at least once (by sending at least one 01h byte to its
controller port). This also affects other devices. As a workaround, one should
always access BOTH controller ports, even if a game uses only one controller.
Code that waits for /ACK=HIGH should use timeouts.<br/>

#### Emulation Note
After sending a byte, the Kernel waits 100 cycles or so, THEN acknowledges any
old IRQ7, and then waits for the new IRQ7. Because of that, emulators can't
trigger IRQ7 immediately within 0 cycles after sending the byte.<br/>

#### BIOS Functions
Controllers are accessed via InitPAD2 and StartPAD2,<br/>
[Joypad Functions](../../kernelbios/joypad-functions.md#joypad-functions)<br/>
Memory cards can be accessed by the filesystem (with device names "bu00:"
(slot1) and "bu10:" (slot2) or so). Before using those device names, call
InitCARD2, StartCARD2, and \_bu\_init, in that order. Formatting, opening,
reading and writing files also work without \_bu\_init. See:<br/>
[Memory Card Functions](../../kernelbios/memory-card-functions.md#memory-card-functions)<br/>

#### Synchronous I/O
The data is transferred in units of bytes, via separate input and output lines.
So, when sending a byte, the hardware simultaneously receives a response
byte.<br/>
One exception is the address byte, which selects either the controller or the
memory card. Until that byte has been sent, neither the controller nor the
memory card is selected. So the first "response" byte should be ignored. It
probably contains more or less stable high-z levels.<br/>
The other exception is when you have sent all command bytes, and still want to
receive further data. Then you need to send dummy command bytes (usually 00h)
to receive the response bytes.<br/>
