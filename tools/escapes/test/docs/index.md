# Specimens

A comment names what the checker must say about the line that follows it.
Every other line on this page, and all of clean.md, must pass.

## Prose

<!-- want: backslash shown -->

A read of the drive takes \<count\> sectors.

<!-- want: text taken for an HTML tag -->

A write to the card takes <count> sectors.

<!-- want: text taken for emphasis -->

The area runs from D#_BASE*8 to D#_END*8 and wraps.

<!-- want: text taken for emphasis -->

Archives (DATA\\*.IDX, DATA\\*.DAT) are nested.

<!-- want: text taken for emphasis -->

The registers D#_MADR and the others in D#_ are 32bit wide.

<!-- want: text taken for superscript -->

The size is 2^N+2^M bytes.

<!-- want: text taken for subscript -->

It takes 10~20/30~40 cycles.

<!-- want: text taken for mark -->

The part named ==Timer 1== is the first.

<!-- want: text taken for key -->

Hold down the ++ctrl++ button.

<!-- want: text taken for critic mark -->

The set {++R4,R5++} is saved.

<!-- want: text taken for critic mark -->

A macro named {>>shift<<} is dropped.

<!-- want: text taken for a link -->

[14h,15h]:<br/>

<!-- want: text taken for emphasis -->

This is **not closed* here.

<!-- want: HTML shown -->

True while a &amp;lt; b holds.

<!-- want: markup shown +1 -->

<div>
A **bold** word in raw HTML.
</div>

## Code

<!-- want: escape shown in code -->

The byte is stored with `sb v0, spu\_port` first.

<!-- want: escape shown in code -->

Ends in `HCLRCTL<br/>` always.

```
  D0_CHCR = 1F801088h
```

<!-- want: escape shown in code +1 -->
<!-- want: escape shown in code +2 -->
<!-- want: escape shown in code +3 -->
<!-- want: escape shown in code +4 -->

```
  D0\_CHCR = 1F801088h
  N\*10h bytes
  a &lt; b
  next line<br/>
```

## Tables

<!-- want: table row has 3 cells, header 2 +2 -->

| Bits | Meaning |
|------|---------|
| 0    | a | b   |
| 1    | c       |

<!-- want: table row has 1 cells, header 2 +2 -->

| Bits | Meaning |
|------|---------|
| 0    |

<!-- want: escape shown in code +2 -->

| Bits | Meaning |
|------|---------|
| 0    | `a \| b` |

<!-- want: table markup shown +1 -->
<!-- want: table markup shown +3 -->

The table is:
| Bits | Meaning |
|------|---------|
| 0    | a       |

## Lists

<!-- want: list item in running text +1 -->
<!-- want: list item in running text +2 -->

There are two variants:
- the first one
- the second one

<!-- want: text run into the list item above +1 -->

- the only one<br/>
Note: This is no part of the list.

<!-- want: list item on the wrong level +1 -->

- the outer one
  - the inner one

## Headings and links

<!-- want: headings differ @1 -->
<!-- want: line turned into a heading -->

The next line is a heading by accident.
---

<!-- want: anchor does not exist -->

See [the registers](clean.md#no-such-heading).

<!-- want: link to nowhere -->

See [the other page](nowhere.md).
