#   Partial-Word Writes to MMIO

[Overview](#overview)<br/>
[Methodology](#methodology)<br/>
[On-die MMIO behavior](#on-die-mmio-behavior)<br/>
[SBUS behavior](#sbus-behavior)<br/>
[Summary table](#summary-table)<br/>
[Practical implications](#practical-implications)<br/>
[Caveats](#caveats)<br/>



##   Overview
The MIPS R3000A asserts byte-enable signals on `sb`/`sh`/`swl`/`swr`
stores, but the PS1's bus fabric does not honor them as a programmer
would expect on RAM. The result is that partial-word writes to
hardware registers behave very differently from partial-word writes
to RAM, and the exact behavior depends on which bus the target
register sits on:

- **On-die MMIO** (IRQ control at `0x1F801070-77h`, DMA control
  registers at `0x1F801080-F7h`, timers, MDEC, etc.) sits on
  the 32-bit data fabric internal to the CPU package. Byte enables
  are ignored; partial-word stores latch a shifted source word in
  full. The one exception measured is the DMA2 block count register
  BCR (`0x1F8010A4`), which honors the byte enables; the other
  channels are expected to do the same.
- **VBUS** (GPU GP0/GP1) is a separate 32-bit bus to the GPU chip.
  `sb` and `sh` behave there as on the on-die registers: the GPU gets
  the shifted source word in full, as one word.
- **SBUS** (SPU, CD-ROM, BIOS ROM, DEV0, DEV8) is an off-die
  system bus whose data path width is per-device, configured via
  bit 12 of each device's Delay/Size register (see
  [Memory Control](memorycontrol.md)). CD-ROM and BIOS ROM are
  configured as 8-bit; SPU is configured as 16-bit; expansion
  ports can use either. For a 32-bit CPU access, the bus interface
  unit decomposes the access into either 2 (16-bit device) or 4
  (8-bit device) consecutive bus cycles, keeping `!CS` active
  and stepping the address. The address is stepped only if bit 13
  of the Delay/Size register is set, as it is for the BIOS defaults
  of the SPU. The SPU specifically latches halfwords
  whenever `SBUS./WR0` strobes; `SBUS./WR1` alone is ignored.

The practical upshot is that idioms like "write one byte of a
register" do not work for hardware registers, and an `sw` to a
16-bit SPU register also writes the neighboring register.

All numbers below are hardware-verified, with the same results on
SCPH-1000, SCPH-5501 and SCPH-7001,
except where noted. The SBUS rules below were measured against
SPU registers, the CD-ROM registers and the BIOS ROM, with both bus
widths, on SCPH-1000, 1001, 5501, 7001, 7501 and 9002.



##   Methodology
For each (target register, op, byte offset, baseline pattern,
source pattern) the test:

```
  set_baseline(target, baseline)        ; full-width store
  $a2 = source                          ; distinguishable bytes
  <op> $a2, off(target_addr)            ; verbatim asm trampoline
  result = readback(target)             ; full-width load
```

Three baselines (`0x00000000`, `0xFFFFFFFF`, `0x11223344`) and
two source patterns (`0xAABBCCDD`, `0xFEDCBA98`) per (target,
op, offset) triple. The asm trampolines force the exact opcode
the C compiler would otherwise legalize. Misaligned `sh` traps
are caught by an installed AdES handler that records the trap
and skips the faulting instruction.

Targets:

- `IMASK` (`0x1F801074`): on-die, 32-bit, low 11 bits valid.
- `DPCR`  (`0x1F8010F0`): on-die, 32-bit, all bits R/W. The
  cleanest readback target.
- `SPU_VOL_MAIN_LEFT` (`0x1F801D80`): SBUS, 16-bit, R/W after
  muting the SPU. Neighbor is `SPU_VOL_MAIN_RIGHT` at `+2`.
- Voice 0 left volume (`0x1F801C00`): SBUS, 16-bit. Confirms
  the behavior is a property of the bus path, not of any
  individual SPU register.



##   On-die MMIO behavior
For 32-bit on-die registers other than BCR the CPU drives a shifted source word on
the 32-bit data bus and the decoder latches the entire word,
regardless of which byte enables are asserted.

The shift is determined by the op and the byte offset:

| op    | bus value driven on `D[31:0]` |
|-------|-------------------------------|
| `sw`  | `src`                         |
| `sb +N`  | `src << (N * 8)`           |
| `sh +0`  | `src`                      |
| `sh +2`  | `src << 16`                |
| `swl +N` | `src >> ((3 - N) * 8)`     |
| `swr +N` | `src << (N * 8)`           |

Example with `src = 0xAABBCCDD` against `DPCR`:

| op     | offset | got after readback |
|--------|--------|--------------------|
| `sw`   | +0     | `0xAABBCCDD`       |
| `sb`   | +0     | `0xAABBCCDD`       |
| `sb`   | +1     | `0xBBCCDD00`       |
| `sb`   | +2     | `0xCCDD0000`       |
| `sb`   | +3     | `0xDD000000`       |
| `sh`   | +0     | `0xAABBCCDD`       |
| `sh`   | +2     | `0xCCDD0000`       |
| `swl`  | +0     | `0x000000AA`       |
| `swl`  | +1     | `0x0000AABB`       |
| `swl`  | +2     | `0x00AABBCC`       |
| `swl`  | +3     | `0xAABBCCDD`       |
| `swr`  | +0     | `0xAABBCCDD`       |
| `swr`  | +1     | `0xBBCCDD00`       |
| `swr`  | +2     | `0xCCDD0000`       |
| `swr`  | +3     | `0xDD000000`       |

In every DPCR case the register is fully overwritten with the bus
value. The pre-write contents do not contribute - results are
identical with baselines `0x00000000`, `0xFFFFFFFF`, and
`0x11223344`. Byte enables do not gate the latch.

`IMASK` follows the same pattern in its 11 valid bits. Bits
11-15 read as zero and bits 16-31 are garbage, usually `0xBF80`
in this test.

The SIO1 halfword registers at `0x1F80105C` and `0x1F80105E` (BR)
take the same shifted bus value, each latching its own 16 bits of it:
`sb +1` writes `0x1F80105C` with `src << 8`, and `sw` at
`0x1F80105C` leaves `0x1F80105E` untouched. See
[the SIO page](../sio/serialinterfacessio.md).

These registers ignore the byte enables too (`sb` and `sh`, except
`sb` only for the CHCR mirror and `I_STAT`):

- DMA2 MADR and CHCR, including the CHCR mirror at `0x1F8010AC`.
- DICR. A byte store to any of its lanes rewrites the enable bits 16-23.
- Timer 2 target and mode.
- `I_STAT`: `sb +1` acknowledges a pending timer 2 interrupt (bit 6),
  because bits 0-7 of the bus value are 0.
- GP0 and GP1: `sb +3` with the command byte, or `sh +2` with the
  command byte in bits 8-15, sends the command with the low parameter
  bits at 0.
- MDEC0, for command words. For example, `sb +3` with `0x40`, or
  `sh +2` with `0x4000`, sends the command `0x40000000`.
- MDEC1: `sb +3` with `0x80` resets the MDEC, `sb +0` with `0x80` does
  nothing.
- The memory control registers at `0x1F801000-23h`.
- `RAM_SIZE` (`0x1F801060`). A store to `+1`, `+2` or `+3` clears bits 0-7
  this way. See [Memory Control](memorycontrol.md) for bit 3, without which the
  RAM can't be read on later consoles.

The other halfword registers of the two serial ports, `SIO_MODE` and `SIO_CTRL`
(`0x1F801048/4Ah` and `0x1F801058/5Ah`), and SIO0's baud rate at `0x1F80104E`,
work like the two SIO1 registers above.

The cache control register at `0xFFFE0130` takes the full source word from `sb`,
`sh` and `sw` at `+0`, and ignores `sb` and `sh` at the other offsets.

DMA2 BCR is different: it changes only the addressed bytes, and keeps the
others. With `0x11223344` in it, `sb +1` of `0xAABBCCDD` gives
`0x1122DD44`, and `sh +2` gives `0xCCDD3344`.

Misaligned `sh` (`+1` and `+3`) traps with `cause=0x10000014`
(ExcCode 5, AdES), or `0x10000414` when an interrupt is pending,
too. The exception fires before the bus
transaction; the register is unchanged.



##   SBUS behavior
The SBUS is the off-die system bus shared by SPU
(`SBUS./CS4`), CD-ROM (`/CS5`), BIOS ROM (`/CS2`), DEV0
(`/CS0`) and DEV8 (no chip select). Address lines are
`SBUS.A[23:0]`. Data lines are `SBUS.D[15:0]`, but each
device is independently configured as 8-bit or 16-bit
via bit 12 of its Delay/Size register (see
[Memory Control](memorycontrol.md)): an 8-bit device uses
only `SBUS.D[7:0]`. Write strobes are `SBUS./WR0` (lower
byte of halfword) and `SBUS./WR1` (upper byte).
`SBUS./WR1` is wired only to the expansion port and not
to other SBUS devices; the SPU and the 8-bit devices do
not consume it.

Because the SBUS data path is at most 16 bits wide, a
32-bit CPU access cannot fit in one bus cycle. The bus
interface unit (BIU) decomposes each CPU access into a
sequence of consecutive bus cycles: 2 cycles for
a 32-bit access on a 16-bit device, 4 cycles for
the same on an 8-bit device, with `!CS` held active and
the address stepped between cycles.

The rules in this section were measured against SPU
registers (16-bit configured). The 16-bit-bus dispatch
rules apply unchanged for any 16-bit-configured SBUS
device that latches on `/WR0`.

A `sh` or `sw` to the CD-ROM registers (8-bit bus) makes one write
per byte, low byte first. With
auto increment off (bit 13 of the Delay/Size register at `0x1F801018`
is 0, the BIOS default) all of them go to the addressed register, so
`sh` of `0x0201` to `0x1F801800` leaves bank 2 selected. With auto
increment on they go to consecutive registers. See
[8-bit bus](#8-bit-bus) for the other stores.

###   BIU dispatch rules

**Number of bus cycles:**

- 4-byte CPU access (`sw`, `swl +3`, `swr +0`): TWO cycles,
  one per halfword.
- 1-, 2-, or 3-byte access (`sb`, `sh`, all other `swl`/`swr`):
  ONE cycle, at the halfword containing the lowest enabled
  byte. Bytes outside that halfword are silently dropped.

**Strobe assertion per issued halfword:**

- 1-byte access (`sb`, `swl +0`, `swr +3`): asserts only `/WR0`
  or `/WR1` per the addressed lane (lane 0 or lane 2 -> `/WR0`;
  lane 1 or lane 3 -> `/WR1`).
- 2-or-more-byte access: asserts BOTH `/WR0` and `/WR1` on each
  issued halfword, regardless of which CPU-side lanes were
  enabled within it.

**SPU latch rule:** the SPU latches the full 16 bits of `SBUS.D`
into the addressed register whenever `/WR0` strobes. `/WR1`
strobing alone does nothing. With the usual Delay/Size value
(`0x200931E1`) the SPU sometimes misses the first halfword of a
4-byte store: the lower register then keeps its old value, while
the upper one is always written. See
[Unstable and Delayed I/O](../spu/soundprocessingunitspu.md#unstable-and-delayed-io).

###   8-bit bus

With bit 12 of the Delay/Size register clear, an access makes one bus
cycle for each of its bytes, also the three of `swl +2` and `swr +1`.
They start at the first byte that is enabled, and the address goes up
by one each time, or stays there if bit 13 is clear. The byte is on
`SBUS.D[7:0]` every time.

The SPU has no address bit 0 and always takes a halfword, whose upper
byte is then `0xFF`. So in this mode `sb +1` does write, and of two
bytes for one register the later one stays. With auto increment on,
over `0x2222:0x1111` (upper:lower register) and with source
`0xAABBCCDD`:

| op               | result          |
|------------------|-----------------|
| `sb +0`, `sb +1` | `0x2222:0xFFDD` |
| `sh +0`          | `0x2222:0xFFCC` |
| `sw`             | `0xFFAA:0xFFCC` |
| `swl +1`         | `0x2222:0xFFAA` |
| `swl +2`         | `0xFFAA:0xFFBB` |
| `swr +1`         | `0xFFBB:0xFFDD` |

###   8-bit device on a 16-bit bus

The CD-ROM controller and the BIOS ROM only have 8 data lines. With
bit 12 set, their reads return `0xFF` for every odd byte. A store to
the CD-ROM registers writes one byte per halfword, and `sb` to an odd
address writes nothing.

###   Loads

Loads are cut up in the same way, by the same two bits. On a 16-bit
bus that leaves `lwl +2` and `lwr +1`, which need three bytes, with
one bus cycle, for the halfword of the first byte. The other halfword
is not read. Its bytes come back as what the upper half of the bus
held after an earlier load, of any address on the SBUS. After an `lw`
of `0x2D3C0F1E` from one voice of the SPU, with `0x1ABC5678` in
another one and `0x11223344` in the CPU register before:

| op       | result       | expected     |
|----------|--------------|--------------|
| `lwl +2` | `0x3C567844` | `0xBC567844` |
| `lwr +1` | `0x112D3C56` | `0x111ABC56` |

So an unaligned word at an odd address, read with the usual `lwr` and
`lwl` pair, is wrong with the BIOS settings of the SPU, and should be
on any other 16-bit device. Byte, halfword and aligned word loads are
right, and so are all loads on an 8-bit bus.

###   SBUS writes to MAINVOL_L

Test target: `SPU_VOL_MAIN_LEFT` at `0x1F801D80`. Neighbor:
`SPU_VOL_MAIN_RIGHT` at `0x1F801D82`. Source `0xAABBCCDD`,
baseline `0x0000` for both registers.

| op       | bytes | issued halfword  | strobe       | bus halfword | reg got | neighbor got |
|----------|-------|------------------|--------------|--------------|---------|--------------|
| `sh +0`  | 2     | low (MAINVOL_L)  | both         | `0xCCDD`     | `0xCCDD`| `0x0000`     |
| `sb +0`  | 1     | low              | `/WR0` only  | `0xCCDD`     | `0xCCDD`| `0x0000`     |
| `sb +1`  | 1     | low              | `/WR1` only  | `0xDD00`     | `0x0000`| `0x0000`     |
| `sb +2`  | 1     | high (MAINVOL_R) | `/WR0` only  | `0xCCDD`     | `0x0000`| `0xCCDD`     |
| `sb +3`  | 1     | high             | `/WR1` only  | `0xDD00`     | `0x0000`| `0x0000`     |
| `swl +0` | 1     | low              | `/WR0` only  | `0x00AA`     | `0x00AA`| `0x0000`     |
| `swl +1` | 2     | low              | both         | `0xAABB`     | `0xAABB`| `0x0000`     |
| `swl +2` | 3     | low              | both         | `0xBBCC`     | `0xBBCC`| `0x0000`     |
| `swl +3` | 4     | both             | both x2      | both         | `0xCCDD`| `0xAABB`     |
| `swr +0` | 4     | both             | both x2      | both         | `0xCCDD`| `0xAABB`     |
| `swr +1` | 3     | low              | both         | `0xDD00`     | `0xDD00`| `0x0000`     |
| `swr +2` | 2     | high             | both         | `0xCCDD`     | `0x0000`| `0xCCDD`     |
| `swr +3` | 1     | high             | `/WR1` only  | `0xDD00`     | `0x0000`| `0x0000`     |

Reading the table:

- `sb +1` and `sb +3` are silent no-ops because their single
  bus cycle asserts only `/WR1`, which the SPU does not
  consume. The register is unchanged regardless of baseline.
- `sb +2` lands in MAINVOL_R, not MAINVOL_L. A "byte 2" address
  decodes to the high halfword on SBUS, so the bus cycle
  targets MAINVOL_R.
- `swl +2` writes 3 bytes (bytes 0+1+2). The lowest enabled byte
  is byte 0, so the bus cycle issues at the low halfword. The
  byte 2 portion that would have spanned into MAINVOL_R is
  silently dropped.
- `swr +1` symmetrically writes 3 bytes (bytes 1+2+3) and issues
  at the low halfword. The byte 2+3 portion that would have
  spanned into MAINVOL_R is dropped.
- `swr +0` (full 32-bit access) splits into two bus cycles and
  hits both registers. This is why an `sw` to a 16-bit SPU
  register also clobbers its neighbor.

The behavior is identical when the target is voice 0 left volume
at `0x1F801C00`. It is a property of the SBUS path, not of the
specific register.

When `/WR0` strobes, the entire 16-bit SBUS data halfword lands
in the addressed register, even on `sb`. With baseline `0xFFFF`
and source `0xAABBCCDD`, an `sb +0` produces `0xCCDD`, not
`0xFFDD` - the high byte of the register is overwritten by the
high byte of the bus data, even though the byte-enable was only
on lane 0. The SPU does not byte-mask within a halfword.



##   Summary table
Per-op behavior at every byte offset, for the two bus types.
"latch full word/halfword" means the register is overwritten
with the full bus payload regardless of byte enables. "drop"
means the register is unchanged. For 4-byte stores (seen with `sw`
and `swl +3`), the SPU can miss the low halfword, see the SPU latch
rule above.

| op   | offset | on-die 32-bit MMIO (not BCR) | SBUS 16-bit-configured (e.g. SPU)       |
|------|--------|-----------------------------|-----------------------------------------|
| `sw` | +0     | full word latched           | both halfwords latched (incl. neighbor) |
| `sh` | +0     | full word, hi half from bus | low halfword latched                    |
| `sh` | +2     | full word, lo half from bus | high halfword latched (in neighbor)     |
| `sh` | +1/+3  | AdES                        | AdES                                    |
| `sb` | +0     | full word latched           | low halfword latched                    |
| `sb` | +1     | full word latched           | drop                                    |
| `sb` | +2     | full word latched           | high halfword latched (in neighbor)     |
| `sb` | +3     | full word latched           | drop                                    |
| `swl`| +0     | full word latched           | low halfword latched                    |
| `swl`| +1     | full word latched           | low halfword latched                    |
| `swl`| +2     | full word latched           | low halfword latched (byte 2 dropped)   |
| `swl`| +3     | full word latched           | both halfwords latched                  |
| `swr`| +0     | full word latched           | both halfwords latched                  |
| `swr`| +1     | full word latched           | low halfword latched (bytes 2+3 dropped) |
| `swr`| +2     | full word latched           | high halfword latched (in neighbor)     |
| `swr`| +3     | full word latched           | drop                                    |



##   Practical implications

- Setting one byte of a 32-bit MMIO register via `sb` does not
  work (except for the DMA BCR registers). The whole register is
  overwritten.
- Read-modify-write idioms like `*reg |= mask` work as expected
  when `reg` is typed as `volatile uint32_t *` for an on-die
  32-bit register, or `volatile uint16_t *` for an SPU register:
  the compiler emits a matching-width load and store, and the
  partial-word rules above never come into play. The hazard is
  aliasing an MMIO register through a different-width pointer
  (e.g., a `volatile uint8_t *` to a 32-bit register) - the store
  becomes an `sb` and clobbers the entire register per the rules
  above (except BCR).
- Loads are simpler: `lb`, `lh`, `lwl` and `lwr` from on-die
  registers, the MDEC status and the SPU return the matching part
  of the word. A load with side effects has them at any width: each
  one of a timer's mode register resets the "Reached COMP Value"
  bit, even if it reads other bytes of the word.
- `sw` to a 16-bit SPU register also writes the neighboring
  register, and can lose the low one. Use `sh` for SPU writes, two
  of them for a register pair.
- `sb` to the high byte of a halfword in any SBUS region (lane
  1 or lane 3 within the addressed word) is a silent no-op on
  the SPU. This does not apply to the CD-ROM, whose registers are
  8 bits wide and are written with `sb` at odd addresses too. Other
  SBUS devices were not tested.
- `swl` and `swr` to MMIO are well-defined but not particularly
  useful for register access: they latch a shifted source
  (`swr` shifts left like `sb`, `swl` shifts right), and on SBUS
  they drop bytes that span halfword boundaries.
- Misaligned `sh` (`+1`/`+3`) AdES-traps cleanly without
  modifying the target register.



##   Caveats

- The results for IMASK, DPCR and the SPU come from SCPH-1000,
  SCPH-5501 and SCPH-7001. The ones for the other on-die registers come from
  SCPH-1001, SCPH-5501 and SCPH-7001 or more consoles. The
  dropped `sb +1` and the `sw` behavior on the SPU were also
  measured on SCPH-1001, on the reverb and voice 0 ADSR
  registers. The on-die MMIO behavior
  is expected to be identical across revisions; the SBUS
  dispatch rules are properties of the bus interface unit on
  the CPU die and should also be revision-stable, but the
  per-strobe SPU latch behavior may differ on SPU revisions
  shipped in other consoles.
- Of the on-die registers, only the ones named above were tested; `swl`
  and `swr` only on IMASK, DPCR, the memory control registers, MDEC1 and the
  serial port registers. Not tested: CHCR `sb +3` (start
  and trigger bits), DICR `sh +2`, timer 2 target `sb +3`, timer 2 mode
  `sb +2`/`+3`. DICR was compared in bits 16-23 only. The other DMA
  channels and timers are expected to behave like DMA2 and timer 2. On
  the SPU, only MAINVOL_L, the voice 0 volumes and ADSR, and the reverb
  registers were tested. The SBUS
  behavior is expected to apply to other 16-bit-configured
  SBUS devices but has not been verified there. CD-ROM and
  BIOS ROM are 8-bit-configured (Delay/Size bit 12 = 0) so the
  number of bus cycles per CPU access differs, see
  [8-bit bus](#8-bit-bus). Writes to the BIOS ROM were not measured.
