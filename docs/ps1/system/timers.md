#   Timers
The CPU is equipped with three 16-bit timers or "root counters":

- timer 0, mapped at `0x1f801100` and clocked by either the system clock or the
  GPU's pixel clock;
- timer 1, mapped at `0x1f801110` and clocked by either the system clock or the
  GPU's horizontal blank signal;
- timer 2, mapped at `0x1f801120` and always running from the system clock, but
  with an optional prescaler to divide it by 8.

Official register and bit names can be found in `timerman.h` in Sony's PS2 IOP
SDK.

#### `0x1f801100 + 0x10*N`: `COUNT`
```
  0-15  Current Counter value (incrementing)
  16-31 Garbage
```
This register increments automatically. It can be written, to set it to any
value. It gets reset to 0000h on any write to the Counter Mode register, and when
reaching the counter overflow condition (either when reaching FFFFh, or when
reaching the selected target value).

Writing a Current value larger than the Target value will not trigger the
condition of Mode CMP, but make the counter run until FFFFh and wrap around to
0000h once, before using the target value.

#### `0x1f801104 + 0x10*N`: `MODE`
```
  0     GATF  Synchronization Enable (0=Free Run, 1=Synchronize via GATM)
  1-2   GATM  Synchronization Mode   (0-3, see lists below)
                Synchronization Modes for Counter 0:
                  0 = Pause counter during Hblank(s)
                  1 = Reset counter to 0000h at the end of each Hblank
                  2 = Count from 0000h during each Hblank, and stay at 0000h outside of Hblank
                  3 = Pause until the end of the first Hblank, then switch to Free Run
                Synchronization Modes for Counter 1:
                  Same as above, but using Vblank instead of Hblank
                (Hblank/Vblank are the times outside of the GP1(06h)/GP1(07h) range)
                (with X1=X2, or X1 or X2 past the end of the scanline, there is no
                Hblank or an endless one, see GPU Timings)
                Synchronization Modes for Counter 2:
                  0 or 3 = Stop counter at current value (forever, no h/v-blank start)
                  1 or 2 = Free Run (same as when Synchronization Disabled)
  3     ZRET  Reset counter to 0000h    (0=After Counter=FFFFh, 1=After Counter=COMP)
  4     CMP   IRQ when Counter=COMP     (0=Disable, 1=Enable)
  5     OVFL  IRQ when Counter=FFFFh    (0=Disable, 1=Enable)
  6     REPT  IRQ Once/Repeat Mode      (0=One-shot, 1=Repeatedly)
  7     LEVL  IRQ Pulse/Toggle Mode     (0=Short INTF=0 Pulse, 1=Toggle INTF on/off)
  8     EXTC  (Timers 0/1) Clock Source (0=System Clock, 1=Dotclock/Hblank)
              (Timer 2)    No effect
  9     PSCL  (Timer 2) Prescaler       (0=Divide by 1, 1=Divide by 8)
              (Timers 0/1) No effect
  10    INTF  Interrupt Request         (0=Yes, 1=No) (Set after Writing)    (W=1) (R)
  11    EQUF  Reached COMP Value        (0=No, 1=Yes) (Reset after Reading)        (R)
  12    OVFF  Reached FFFFh Value       (0=No, 1=Yes) (Reset after Reading)        (R)
  13-15       Unused/zero               ("NTPS" on PS2 IOP)
  16-31       Garbage (next opcode)
```
In one-shot mode, the IRQ is pulsed/toggled only once. One-shot mode doesn't stop
the counter, it just suppresses any further IRQs until a new write to the Mode
register or to the Current value occurs. If both IRQ conditions are enabled in
Bit4-5, then one-shot mode triggers only one of those conditions, whichever
occurs first.

Normally, Pulse mode should be used. There, INTF is permanently set, except for a
few clock cycles when an IRQ occurs. In Toggle mode, INTF is set after writing to
the Mode register, and becomes inverted on each IRQ. If Toggle mode is combined
with one-shot mode, INTF remains zero after the IRQ. If it is combined with
repeat mode, INTF is inverted on each IRQ, so IRQ4/5/6 are triggered only each
2nd time, ie. when INTF changes from 1 to 0.

The "free run" mode is simply saying that the counter will not reset at a given
threshold value.

#### `0x1f801108 + 0x10*N`: `COMP` / `TARGET`
```
  0-15  Counter Target value
  16-31 Garbage
```
When the ZRET flag is set, the counter increments up to (and including) the selected
target value, and does then restart at 0000h. PS2 IOP documentation calls this
register `COMP` but symbol names in PS1 libraries refer to it as `TARGET`.

#### Dotclock/Hblank
For more info on dotclock and hblank timings, see:

[Timings](../gpu/timings.md#timings)

Caution: Reading the Current Counter Value can be a little unstable when using
dotclk or hblank as clock source. The GPU clock isn't in sync with the CPU clock,
so the timer may get changed during the CPU read cycle. As a workaround, repeat
reading the timer until the received value is the same as (or slightly bigger
than) the previous value.

#### Reset and Wrap
When resetting the Counter by writing the Mode register, it will stay at 0000h
for 2 clock cycles before counting up.

When writing the Current value, it will stay at the written value for 2 clock
cycles before counting up or checking against Target overflows.

When wrapping around at FFFFh (ZRET not set), it will stay at 0000h for only
1 clock cycle.

When being reset to 0000h by reaching the Target value (ZRET set), it will
stay at 0000h for 2 clock cycles.

With the system clock, a target of T repeats every T+2 cycles on all
timers. With System Clock/8 on Timer 2, the period is
exactly T*8 cycles, so target 21168 at /8 gives 169344 cycles, exactly 5 ms.
Wrapping at FFFFh takes exactly 10000h counts on both sources.

Example behavior with COMP Value of 0001h and ZRET set:
```
clock cycle 0 - Counter Value = 0000h
clock cycle 1 - Counter Value = 0000h
clock cycle 2 - Counter Value = 0001h
clock cycle 3 - Counter Value = 0000h
clock cycle 4 - Counter Value = 0000h
clock cycle 5 - Counter Value = 0001h
```
