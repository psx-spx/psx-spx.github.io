#   Additional Inputs
#### Reset Button
PSX only (not PSone). Reboots the PSX via /RESET signal. It was probably
included for forcefully getting through the WHOLE BIOS Intro, which perhaps
makes it rather useless/annoying. It is unknown if it clears ALL memory during
reboot.<br/>

#### CDROM Shell Open
Status bit of the CDROM controller. Can be used to sense if the shell is
opened. It also memorizes if the shell was opened since the last check, which
allows sensing possible disk changes.<br/>

#### PocketStation
Memory Card with built-in LCD screen and Buttons, which can be used as a
miniature handheld console. However, when it is connected to the PSX, the
buttons vanish in the cartridge slot, so they cannot be used as additional
inputs for PSX games.<br/>

#### Serial Port PSX only (not PSone)
With an external adaptor (voltage conversion), the serial port can be used
(among others) to connect an RS232 Serial Mouse. However, most or all
commercial games with mouse input probably support only Sony's Mouse on the
controller port, rather than standard RS232 devices on the serial port. This is
not certain.<br/>

#### TTY Debug Terminal
If present, the external DUART can be used for external keyboard input. At the
BIOS side, this is supported as "std\_in".<br/>
