#   Controller and Memory Card Signals
#### Overview

![Controller packet overview](waveforms/overview.svg)

Dashed lines are high impedance, grey areas are don't care.

#### Address byte (01h) being sent

The address byte, followed by the first bits of the command byte (42h) and of
the controller's reply (41h).

![Address byte being sent](waveforms/address-byte.svg)

The vertical lines mark the falling clock edges.

Notes:

- All bytes are sent LSB first.
- The standard baud rate used by the kernel is ~250 kHz. Some controllers and
  memory cards may work with faster rates, but others will not.
- The clock polarity is high-when-idle (sometimes referred to as CPOL=1). Each
  bit is output on a falling clock edge and sampled by the other end on the
  rising clock edge that follows it (CPHA=1).
- The device has to pull /ACK low for a moment to request the host to transfer
  another byte. Once the last byte of the packet is transferred, the device shall
  no longer pulse /ACK. Controllers hold it low for about 1.8 to 4.5 µs (60-155
  clock cycles, depending on the model). A PocketStation holds it for about 2 µs
  on the first byte of a command, and only about 1.4 µs (46 cycles) on the
  following ones.
- The kernel's controller driver will time out if /ACK is not pulled low by the
  device within about 104 µs from the end of the first byte, or about 76 µs from
  the end of a later one (measured for the second to the fifth byte, with no
  device answering). The driver also clears any pending IRQ7 shortly after writing each
  byte, while that byte is still being shifted out, so an /ACK pulse sent
  before that point is lost.
- Devices should not respond immediately when /CS is asserted, but should wait
  for the address byte to be sent and only send an /ACK pulse back and start
  replying with data if the address matches.
