#   Memory Card Data Format
#### Data Size
```
  Total Memory 128KB = 131072 bytes = 20000h bytes
  1 Block 8KB = 8192 bytes = 2000h bytes
  1 Frame 128 bytes = 80h bytes
```
The memory is split into 16 blocks (of 8 Kbytes each), and each block is split
into 64 sectors (of 128 bytes each). The first block is used as Directory. The
remaining 15 blocks contain Files. Each file can occupy one or more
blocks.<br/>

#### Header Frame (Block 0, Frame 0)
```
  00h-01h Memory Card ID (ASCII "MC")
  02h-7Eh Unused (zero)
  7Fh     Checksum (all above bytes XORed with each other) (usually 0Eh)
```

#### Directory Frames (Block 0, Frame 1..15)
```
  00h-03h Block Allocation State
            00000051h - In use ;first-or-only block of a file
            00000052h - In use ;middle block of a file (if 3 or more blocks)
            00000053h - In use ;last block of a file   (if 2 or more blocks)
            000000A0h - Free   ;freshly formatted
            000000A1h - Free   ;deleted (first-or-only block of file)
            000000A2h - Free   ;deleted (middle block of file)
            000000A3h - Free   ;deleted (last block of file)
  04h-07h Filesize in bytes (2000h..1E000h; in multiples of 8Kbytes)
  08h-09h Pointer to the NEXT block number (minus 1) used by the file
            (ie. 0..14 for Block Number 1..15) (or FFFFh if last-or-only block)
  0Ah-1Eh Filename in ASCII, terminated by 00h (max 20 chars, plus ending 00h)
  1Fh     Zero (unused)
  20h-7Eh Garbage (usually 00h-filled)
  7Fh     Checksum (all above bytes XORed with each other)
```
Filesize [04h..07h] and Filename [0Ah..1Eh] are stored only in the first
directory entry of a file (ie. with State=51h or A1h), other directory entries
have those bytes zero-filled (or, if the BIOS created the file in the blocks of
deleted files, still filled with the old values).<br/>

#### Filename Notes
The first few letters of the filename should indicate the game to which the
file belongs. For commercial games this is conventionally done like so: Two
character region code:<br/>
```
  "BI"=Japan, "BE"=Europe, "BA"=America
```
followed by 10 character game code,<br/>
```
  in "AAAA-NNNNN" form     ;for Pocketstation executables replace "-" by "P"
```
The "AAAA" part implies the region too: SLPS/SCPS=Japan, SLUS/SCUS=America,
SLES/SCES=Europe. SCxS means Made by Sony, SLxS means Licensed by Sony. The
game code is followed by up to 8 characters,<br/>
```
  "abcdefgh"
```
This part may identify the file if the game uses multiple files. It often
contains a random string which seems to be allowed to contain any chars in
range of 20h..7Fh. Of course it shouldn't contain "?" and "\*" wildcards.<br/>

#### Broken Sector List (Block 0, Frame 16..35)
```
  00h-03h Broken Sector Number (Block*64+Frame) (FFFFFFFFh=None)
  04h-7Eh Garbage (usually 00h-filled) (the BIOS format function writes
          [08h..09h]=FFFFh, and 00h elsewhere)
  7Fh     Checksum (all above bytes XORed with each other)
```
The BIOS format function writes only frame 0 to 35, ie. the header, 15 free
directory entries, and an empty broken sector list. All other frames of the card
keep their old content.<br/>
If Block0/Frame(16+N) indicates that a given sector is broken, then the data
for that sector is stored in Block0/Frame(36+N).<br/>

#### Broken Sector Replacement Data (Block 0, Frame 36..55)
```
  00h-7Fh Data (usually FFh-filled, if there's no broken sector)
```

#### Unused Frames (Block 0, Frame 56..62)
```
  00h-7Fh Unused (usually FFh-filled)
```

#### Write Test Frame (Block 0, Frame 63)
The BIOS uses this frame for dummy writes, which reset the card change flag. When
it loads the directory (except in \_card\_load), it reads frame 0, and writes the
same data to frame 63, so that is usually the same as frame 0 ("MC", 125
zero-bytes, plus checksum 0Eh). The
card\_write\_test function writes the data that is left in the BIOS sector
buffer.<br/>

#### Title Frame (Block 1..15, Frame 0) (in first block of file only)
```
  00h-01h  ID (ASCII "SC")
  02h      Icon Display Flag
             11h...Icon has 1 frame  (static) (same image shown forever)
             12h...Icon has 2 frames (animated) (changes every 16 frames)
             13h...Icon has 3 frames (animated) (changes every 11 frames)
            Values other than 11h..13h are treated as a corrupted file
            (causing the file not to be listed in the bootmenu)
  03h      Number of blocks used by the file (1-15)  "icon block count"
                   (the bootmenu of v1.0 and v1.1 does not list the file if
                   this is not 1-15; v2.0 and up ignore this byte, and use
                   the filesize instead)
                   (reportedly some files have title frames in ALL of
                   their blocks, not only in their FIRST block)
  04h-43h  Title in Shift-JIS format (64 bytes = max 32 characters)
  44h-4Fh  Reserved (00h)
  50h-5Fh  Reserved (00h)  ;<-- this region is used for the Pocketstation
  60h-7Fh  Icon 16 Color Palette Data (each entry is 16bit CLUT)
```
For more info on entries [50h..5Fh], see<br/>
[Pocketstation File Header/Icons](../pocketstation.md#pocketstation-file-headericons)<br/>

#### Icon Frame(s) (Block 1..15, Frame 1..3) (in first block of file only)
```
  00h-7Fh  Icon Bitmap (16x16 pixels, 4bit color depth)
```
Note: The icons are shown in the BIOS bootmenu (which appears when starting the
PlayStation without a CDROM inserted). A file that uses several blocks is shown
with one copy of the icon per block. The animation rates are the same in PAL and
NTSC BIOSes: they count drawn frames, usually one per Vblank. The bootmenu
does not check the "SC" ID (all taken from the BIOS code, not tested).<br/>
The icons are drawn via GP0(2Ch)
command, ie. as Textured four-point polygon, opaque, with texture-blending. The
24bit blending color is 808080h, so it's quite the same as raw texture without
blending. Exceptions are the selected icon, whose brightness goes up and down, and
the icons of the other memory card, which are drawn with 404040h (in v1.0 to v4.1,
but not in v4.4 and v4.5). As
semi-transparency is disabled, Palette/CLUT values can be
0000h=FullyTransparent, or 8000h=SolidBlack. The icons are usually shown on a
black background, so it doesn't make much of a difference.<br/>

#### Data Frame(s) (Block 1..15, Frame N..63; N=excluding any Title/Icon Frames)
```
  00h-7Fh  Data
```
Note: Files that occupy more than one block have only ONE Title area, and only
one Icon area (in the first sector(s) of their first block). The additional
blocks use sectors 0..63 for plain data.<br/>

#### Shift-JIS Character Set (16bit) (used in Title Frames)
Can contain japanese or english text. English characters are encoded like
so:<br/>
```
  81h,40h      --> SPC
  81h,43h..97h --> punctuation marks
  82h,4Fh..58h --> "0..9"
  82h,60h..79h --> "A..Z"
  82h,81h..9Ah --> "a..z"
```
Titles shorter than 32 characters are padded with 00h-bytes.<br/>
Note: The titles are usually in 16bit format, even if they consist of raw
english text. However, the BIOS memory card manager also accepts 8bit
characters 20h..7Eh, and shows them with the 16bit font.<br/>
The BIOS shows the title in two lines of 16 characters. The first 32 bytes of the
title are for the first line, and the other 32 bytes are for the second line. So
8bit titles should have max 15 characters: With more characters, the first lines
(and with more than 47 characters, also the second lines) of the following files
are shown at the wrong files. The BIOS accepts the 16bit
codes 8140h..84BEh and 889Fh..9872h. If a title contains any other code (eg. 7Fh,
or 8bit katakana A1h..DFh), then the BIOS cannot draw the first or second lines of
all titles of that memory card (taken from the BIOS code, not tested).<br/>
For displaying Titles, the BIOS includes a complete Shift-JIS character set,<br/>
[Character Sets](../../kernelbios/character-sets.md#character-sets)<br/>
Shift-JIS is focused on asian languages, and does NOT include european letters
(eg. those with accent marks). Although the non-japanese PSX BIOSes DO include a
european character set, the BIOS memory card manager does not translate
any title character codes to that character set region.<br/>
