# Clean text

##### DMA channel 0-6 (D#\_CHCR) \*.BIN and &lt;param\>
See [the registers](#d_chcr-2) and <https://psx-spx.consoledev.net/>, or
[the first page](index.md#prose). Tom &amp; Jerry, `a<b`, ``a ` b``.

#### D#\_CHCR (2)
The registers D#\_MADR and D#\_CHCR are at 1F80108Ch+N\*10h and 1F801088h+N\*10h,
the set 8000h\*255/256 is *not* rounded, **NOTE** that _this_ is emphasis, and
~~this~~ is struck out. src &lt; dst, a <> b, a \> b, "aab" --\> "aaa".<br/>
Files in IFB\HANGAR\\\*.CC and S\*\\\*.NSD, "\" ends it, reserved: \*/:;?\<br/>
\*\* sub\_function 51h: the value is about
- 5 or
2. More than 2 is an error.

(\*) Bits 3-0, 2^N, ~20 cycles, ==== and a|b are plain here.

- one item, which goes on
in the next line
- another
    - nested `D0_CHCR`

In this order:

1. first
2. second

Text after a list.

```c
  x = a*b*c; y = *p; /* \*.STR, MOVIE\*.STR, IC\TAN.CDB */  if (a < b && c > d)
  \_____/  a|b  __/_L_\__  "\n"  ==text==  ~~x~~  <count>  2^N
```

| Bits  | Meaning \*         |
|-------|--------------------|
| 0     | a\|b, `c`, 4\*N    |
| 1-2   |                    |

=== "One"

    Indented text of the first tab, with *emphasis*.

=== "Two"

    ```
    a_b_c * d
    ```
