#   Number/String/Character Conversion
#### A(0Eh) - abs(val)
`int abs(int val);`<br/>
#### A(0Fh) - labs(val)  ;exactly same as "abs"
`long labs(long val);`<br/>
Returns the absolute value (if val&lt;0 then R2=-val, else R2=val).<br/>

#### A(0Ah) - todigit(char)
`int todigit(int c);`<br/>
Takes the incoming character, ANDed with FFh, and returns 0..9 for characters
"0..9" and 10..35 for "A..Z" or "a..z", or 0098967Fh (9,999,999 decimal) for
any other 7bit characters, or garbage for characters 80h..FFh.<br/>

#### A(25h) - toupper(char)
`int toupper(int c);`<br/>
#### A(26h) - tolower(char)
`int tolower(int c);`<br/>
Returns the incoming character, ANDed with FFh, with letters "A..Z" converted to
uppercase/lowercase format accordingly. Works only for chars 00h..7Fh. Some
characters in range 80h..FFh are left unchanged. Others are randomly "adjusted"
by adding/subtracting 20h, and by sign-expanding the result to 32bits.<br/>

#### A(0Dh) - strtol(src, src\_end, base)
`long strtol(const char *src, char **src_end, int base);`<br/>
Converts a string to a number. The function skips any leading "blank"
characters. These are 09h..0Dh, and 20h (ie. TAB, CR, LF, SPC, and some others).
Some characters in range 80h..FFh are accidentally treated as "blank", too.<br/>
The incoming base value should be in range 2..11. The function also accepts the
buggy values in range of 12..36. For values other than 2..36 it defaults to
decimal/base10. The used numeric digits are "0..9" and "A..Z" (or less when base
is smaller than 36).<br/>
The string may have a negative sign prefix "-" (negates the result). A "+" is
NOT recognized, and will be treated as the end of the string. Additionally, the
string may contain prefixes "0b" (binary/base2), "0x" (hex/base16), or "o"
(octal/base8). For octal, only "o" works, not "0o". The prefixes override the
incoming "base" value.<br/>
BUG: Incoming base values greater than 11 don't work due to the prefix feature.
For example, base=16 with string "0b11" will be treated as 11 binary, and
base=36 with string "o55" will be treated as 55 octal. The only workaround would
be to add/remove leading "0" characters, ie. "b11" or "00b11" or "0o55" would
work okay.<br/>
Finally, the function initializes result=0, and then processes the digits as
"result=result\*base+digit" (without any overflow checks) until it reaches an
unknown digit, or a digit\>=base. So the string may end with 00h, or with any
other unexpected characters.<br/>
The function accepts both uppercase and lowercase characters (both as prefixes,
and as numeric digits). The function returns R2=result, and
[src\_end]=end\_address (ie. usually the address of the ending 00h byte; or of
any other unexpected end-byte). If src points to 00000000h, then the function
returns r2=0, and leaves [src\_end] unchanged.<br/>
Caution: src\_end must be a valid address. Unlike in the C standard, passing 0
isn't handled, the end\_address is then written to [00000000h].<br/>

#### A(0Ch) - strtoul(src, src\_end, base)
`unsigned long strtoul(const char *src, char **src_end, int base);`<br/>
Same as "strtol" except that it doesn't recognize the "-" sign prefix (ie.
works only for unsigned numbers).<br/>

#### A(10h) - atoi(src)
`int atoi(const char *src);`<br/>
#### A(11h) - atol(src)  ;exactly same as "atoi" (but slightly slower)
`long atol(const char *src);`<br/>
Same as "strtol", except that it doesn't return the string end address in
[src\_end], and except that it defaults to base=10. It still supports prefixes,
allowing to use base2,8,16.<br/>
CAUTION: This function treats "0" (a leading ZERO digit) as OCTAL prefix, unlike
strtol, which uses the "o" letter as octal prefix. The "0x" and "0b" prefixes
work as usual.<br/>

#### A(12h) - atob(src, num\_dst)
`char *atob(const char *src, int *num_dst);`<br/>
Calls "strtol(str,src\_end,10)", and does then exchange the two return values
(ie. sets R2=[src\_end], and [num\_dst]=value\_32bit).<br/>

#### A(0Bh) - atof(src) ;USES (ABSENT) COP1 FPU !!!
`double atof(const char *src);`<br/>
#### A(32h) - strtod(src, src\_end) ;USES (ABSENT) COP1 FPU !!!
`double strtod(const char *src, char **src_end);`<br/>
These functions are intended to convert strings to floating point numbers.
However, they are accidentally compiled for MIPS processors with COP1 floating
point unit. That unit is not installed in the PSX, nor does the BIOS support a
COP1 software emulation. So calling these functions will produce a coprocessor
exception, causing the PSX to lock up via A(40h)
SystemErrorUnresolvedException.<br/>

#### Note
On other systems (eg. 8bit computers), "abs/atoi" (integer) and "labs/atol"
(long) may act differently. However, on the Playstation, both use signed 32bit
values.<br/>
