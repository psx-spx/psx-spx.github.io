#!/usr/bin/env python3
"""Draw how interrupt requests reach the CPU.

    python3 tools/diagrams/interrupts.py

Writes docs/ps1/system/diagrams/interrupt-chain.svg. The SVG is committed,
nothing runs this at build time. Boxes and wires follow tools/diagrams/cdrom.py;
a note is (x, y, text) in the dimmer text colour.
"""
import os

from boxes import render

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'ps1', 'system',
                   'diagrams')


def chain():
    boxes = [
        (20, 20, 180, 120, 'IRQ sources', 'VBLANK, GPU, CDROM,', 'DMA, TMR0-2,',
         'controller/memcard,', 'SIO, SPU,', 'lightpen/PIO'),
        (250, 40, 140, 70, 'I_STAT', '1F801070h', 'edge latch'),
        (440, 40, 140, 70, 'AND I_MASK', '1F801074h', 'per device'),
        (630, 40, 120, 70, 'OR', '11 bits -> 1'),
        (800, 40, 180, 70, 'CAUSE IP10', 'hardware line 0', 'no latch'),
        (800, 200, 180, 60, 'AND SR.IM10', 'master gate'),
        (20, 200, 180, 60, 'CAUSE IP8-9', 'software, R/W'),
        (250, 200, 140, 60, 'AND SR.IM8-9'),
        (560, 200, 140, 60, 'OR'),
        (560, 320, 140, 60, 'AND SR.IEc'),
        (800, 320, 180, 60, 'Exception', 'ExcCode 0, INT'),
    ]
    wires = [
        ([(200, 75), (250, 75)], '>', '', 0, 0),
        ([(390, 75), (440, 75)], '>', '', 0, 0),
        ([(580, 75), (630, 75)], '>', '', 0, 0),
        ([(750, 75), (800, 75)], '>', '', 0, 0),
        ([(890, 110), (890, 200)], '>', '', 0, 0),
        ([(800, 230), (700, 230)], '>', '', 0, 0),
        ([(200, 230), (250, 230)], '>', '', 0, 0),
        ([(390, 230), (560, 230)], '>', '', 0, 0),
        ([(630, 260), (630, 320)], '>', '', 0, 0),
        ([(700, 350), (800, 350)], '>', '', 0, 0),
    ]
    notes = [
        (770, 145, 'IP11-15 (lines 1-5):'),
        (770, 159, 'not connected, read 0'),
        (315, 75 + 50, 'write 0 to acknowledge'),
    ]
    render(OUT, 'interrupt-chain.svg',
           'Interrupt requests from I_STAT to the CPU exception', boxes, wires, 1000, 400,
           notes)


os.makedirs(OUT, exist_ok=True)
chain()
