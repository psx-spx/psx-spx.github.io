#   Executables and Debug Files

##   CDROM File Playstation EXE and SYSTEM.CNF
#### SYSTEM.CNF
Contains boot info in ASCII/TXT format, similar to the CONFIG.SYS or
AUTOEXEC.BAT files for MSDOS. A typical SYSTEM.CNF would look like so:<br/>
```
  BOOT = cdrom:\abcd_123.45;1 arg ;boot exe (drive:\path\name.ext;version)
  TCB = 4                         ;HEX (=4 decimal)   ;max number of threads
  EVENT = 10                      ;HEX (=16 decimal)  ;max number of events
  STACK = 801FFF00                ;HEX (=memtop-256)
```
The first line specifies the executable to load:<br/>

- "cdrom:" is the drive, and "\" is the root directory.
- "abcd\_123.45" is the filename. It is case-insensitive, the real name in the
  disk directory would be uppercase, ie. "ABCD\_123.45".
- ";1" is the file's version number, an ISO-filesystem specific feature. The
  version number should be usually/always 1.
- "arg" may contain an optional 128-byte command line argument string. It is
  copied to address 00000180h, where it may be interpreted by the executable.
  Most or all games don't use that feature.

Each line in the file should be terminated by 0Dh,0Ah characters. Some retail
discs have only 0Ah (eg. Final Fantasy IX France), so that does work, too. It is
not known if only 0Dh works.<br/>
All four lines should be present. If a line is missing, or doesn't contain a
number, then its value is 0 (rather than some default value):<br/>

- Without EVENT, the BIOS hangs before starting the executable.
- Without TCB, the executable is started, but the kernel has no memory allocated
  for storing its registers, and overwrites other kernel memory on exceptions.
- Without STACK, the executable is started with the stack pointer of the kernel.

If the SYSTEM.CNF file doesn't exist, then the BIOS starts "cdrom:PSX.EXE;1" with
TCB=4, EVENT=10h, and STACK=801FFF00h.<br/>

#### ABCD\_123.45
This is a normal executable, exactly as for the .EXE files described below. Its
filename/extension is taken from the game code, which is the "ABCD-12345" text
that is printed on the CD cover. The minus is replaced by an underscore. Due to
the 8-letter filename limit, the last two characters are stored in the
extension region.<br/>
That "XXXX\_NNN.NN" naming convention seems to apply for all officially licensed
PSX games. Wild Arms does unconventionally have the file in a separate folder,
"EXE\SCUS\_946.08".<br/>

#### PSX.EXE (Boot-Executable) (default filename when SYSTEM.CNF doesn't exist)
#### XXXX\_NNN.NN (Boot-Executable) (with filename as specified in SYSTEM.CNF)
#### FILENAME.EXE (General-Purpose Executable)
PSX executables have an 800h-byte header, followed by the code/data.<br/>
```
  000h-007h ASCII ID "PS-X EXE" (or "SCE EXE",00h, eg. Motor Toon GP 1+2 Japan)
  008h-00Fh Zerofilled (or 800h and File Offset of Data section, or garbage)
  010h      Initial PC                   (usually 80010000h, or higher)
  014h      Initial GP/R28               (usually 0)
  018h      Destination Address in RAM   (usually 80010000h, or higher)
  01Ch      Filesize (must be N*800h)    (excluding 800h-byte header)
  020h      Data section Start Address   (usually 0)
  024h      Data Section Size in bytes   (usually 0)
  028h      BSS section Start Address    (usually 0) (when below Size=None)
  02Ch      BSS section Size in bytes    (usually 0) (0=None)
  030h      Initial SP/R29 & FP/R30 Base (usually 801FFFF0h) (or 0=None)
  034h      Initial SP/R29 & FP/R30 Offs (usually 0, added to above Base)
  038h-04Bh Reserved for A(43h) Function (should be zerofilled in exefile)
  04Ch-xxxh ASCII marker
             "Sony Computer Entertainment Inc. for Japan area"
             "Sony Computer Entertainment Inc. for Europe area"
             "Sony Computer Entertainment Inc. for North America area"
             (or often zerofilled in some homebrew files)
             (the BIOS doesn't verify this string, and boots fine without it)
  xxxh-7FFh Zerofilled
  800h...   Code/Data                  (loaded to entry[018h] and up)
```
The code/data is simply loaded to the specified destination address, ie. unlike
in MSDOS .EXE files, there is no relocation info in the header.<br/>
The BIOS loads exactly [01Ch] bytes, without rounding. Anything after that in
the file is ignored. When booting from CD-ROM, [01Ch] really must be a multiple
of 800h. The CD-ROM device rejects any read whose length or file position is
not a multiple of 800h (EINVAL, nothing transferred), and Load (A(42h)) does
not check the read result. The exe then starts on whatever was already in RAM
at [018h]. PC-side loaders do not all follow this, some send the whole file
regardless of [01Ch].<br/>
Note: In bootfiles, SP is usually 801FFFF0h (ie. not 801FFF00h as in
system.cnf). When SP is 0, the unmodified caller's stack is used. In most
cases, the stack values in the exeheader seem to be ignored though (eg.
replaced by the SYSTEM.CNF value). Manually calling DoExecute is an
exception.<br/>
The memfill region is zerofilled by a "relative" fast word-by-word fill, so the
address must be a multiple of 4, and the size is rounded up to whole words.
Despite the word-by-word filling, it is still slow, because the memfill executes
in uncached slow ROM.<br/>
The reserved region at [038h-04Bh] is internally used by the BIOS to memorize
the caller's SP,R30,R28,RA,R16 registers (in that order). It is unknown why this
information is saved in the exe header, rather than on the caller's stack.<br/>
In addition to the initial PC,R28,SP,R30 values that are contained in the
header, two parameter values are passed to the executable, in the R4 and R5
registers. Usually those values are simply R4=1 and R5=0.<br/>
Like normal functions, the executable can return control to the caller by
jumping to the incoming RA address. This requires that it hasn't destroyed the
stack or other important memory locations, and that it has pushed/popped all
registers. Returning works only for non-boot executables. If the boot
executable returns to the BIOS, then the BIOS will simply lock itself up by
calling the "SystemErrorBootOrDiskFailure" function.<br/>

#### Relocatable EXE
Fade to Black (CINE.EXR) contains ID "PS-X EXR" (instead of "PS-X EXE") and
string "PSX Relocable File - Delphine Software Int.". This is a custom
relocatable exe file. It is unsupported by the PSX kernel.<br/>
```
  000h-04Bh As in PS-X EXE (but with addresses relative to begin of Code/Data)
  04Ch      ASCII string (see above)
  088h      Number of Relocations (N)
  08Ch      Unknown (BSS Start+BSS Size+27FDh)
  800h N*4  Relocation Table (word index in Code/Data, ie. offset/4) (increasing)
  ...  ..   Padding to 800h-byte boundary
  ...  ..   Code/Data
```

#### MSDOS.EXE and WINDOWS.EXE Files
Some PSX discs contain DOS or Windows .EXE files (with "MZ" headers), eg.
devkit leftovers, or demos/gimmicks.<br/>



##   CDROM File PsyQ .CPE Files (Debug Executables)
#### Fileheader
```
  00h 4   File ID (01455043h aka "CPE",01h)
```

#### Chunk 00h: End of File
```
  00h 1   Chunk ID (00h)
```

#### Chunk 01h: Load Data
```
  00h 1   Chunk ID (01h)
  01h 4   Address (usually 80010000h and up)
  05h 4   Size (LEN)
  09h LEN Data (binary EXE code/data)
```
Theoretically, this could contain the whole EXE body in a single chunk.
However, the PsyQ files usually contain hundreds of small chunks (with
each function and each data item in a separate chunk). For converting CPE to
EXE, use "ExeOffset = (CpeAddress AND 1FFFFFFFh)-10000h+800h".<br/>

#### Chunk 02h: Run Address (whatever, optional, usually not used in CPE files)
```
  00h 1   Chunk ID (02h)
  01h 4   Address
```
Unknown what this is. It's not the entrypoint (which is set via chunk 03h).
Maybe intended to change the default load address (usually 80010000h)?<br/>

#### Chunk 03h: Set Value 32bit (LEN=4) (used for entrypoint)
#### Chunk 04h: Set Value 16bit (LEN=2) (unused)
#### Chunk 05h: Set Value 8bit  (LEN=1) (unused)
#### Chunk 06h: Set Value 24bit (LEN=3) (unused)
```
  00h 1   Chunk ID (03h..06h)
  01h 2   Register (usually 0090h=Initial PC, aka Entrypoint)
  03h LEN Value (8bit..32bit)
```

#### Chunk 07h: Select Workspace (whatever, optional, usually not used in CPE)
```
  00h 1   Chunk ID (07h)
  01h 4   Workspace number (usually 00000000h)
```

#### Chunk 08h: Select Unit (whatever, usually first chunk in CPE file)
```
  00h 1   Chunk ID (08h)
  01h 1   Unit (usually 00h)
```

#### Example from LameGuy's sample.cpe:
```
  0000h 4    File ID ("CPE",01h)
  0004h 2    Select Unit 0            (08h,00h)
  0006h 7    Set Entrypoint 8001731Ch (03h,0090h,8001731Ch)
  000Dh 0Dh  Load   (01h,800195F8h,00000004h,0,0,0,0)
  001Ah ..   Load   (01h,80010000h,0000002Bh,...)
  004Eh ..   Load   (01h,8001065Ch,00000120h,...)
  0177h ...  Load   (01h,8001077Ch,0000012Ch,...)
  02ACh ...  Load   (01h,800108A8h,000000A4h,...)
  ...   ...  Load   (...)
  98F4h ...  Load   (01h,800195F0h,00000008h,...)
  9905h 1    End    (00h)
```



##   CDROM File PsyQ .SYM Files (Debug Information)
PsyQ .SYM Files contain debug info, usually bundled with PsyQ .MAP and PsyQ .CPE
files. Those files are generated by PsyQ tools, which appear to be still in use
for homebrew PSX titles.<br/>
The files are occasionally also found on PSX CDROMs:<br/>
```
  Legacy of Kain PAL version (\DEGUG\NTSC\KAIN2.SYM+MAP+CPE)
  RC Revenge (\RELEASE.SYM)
  Twisted Metal: Small Brawl (MagDemo54: TMSB\TM.SYM)
  Jackie Chan Stuntmaster (GAME_REL.SYM+CPE)
  SnoCross Championship Racing (MagDemo37: SNOCROSS\SNOW.TOC\SNOW.MAP)
  Sled Storm (MagDemo24: DEBUG\MAIN.MAP)
  E.T. Interplanetary Mission (MagDemo54: MEGA\MEGA.CSH\* has SYM+CPE+MAP)
```

#### Fileheader .SYM
```
  00h 4  File ID ("MND",01h)
  04h 4  Whatever (0,0,0,0)    ;TOMB5: 0,02h,0,0
  08h .. Chunks (see below)
```

#### Symbol Chunks

##### Chunk 01h: Symbol (Immediate, eg. memsize, or membase)
##### Chunk 02h: Symbol (Function Address for Internal &amp; External Functions)
##### Chunk 05h: Symbol (Local Immediate, eg. structure offsets in .ASM files)
##### Chunk 06h: Symbol (Local Address, ie. for static functions/variables)
```
  00h 4   Address/Value
  04h 1   Chunk ID (01h/02h/05h/06h)
  05h 1   Symbol Length (LEN)
  06h LEN Symbol (eg. "VSync")
```

#### Source Code Line Chunks

##### Chunk 80h: Source Code Line Numbers: Address for 1 Line
```
  00h 4   Address (for 1 line, starting at current line)
  04h 1   Chunk ID (80h)
```

##### Chunk 82h: Source Code Line Numbers: Address for N Lines (8bit)
```
  00h 4   Address (for N lines, starting at current line)
  04h 1   Chunk ID (82h)
  05h 1   Number of Lines (00h=None, or 02h and up)
```

##### Chunk 84h: Source Code Line Numbers: Address for NN Lines (16bit)
```
  00h 4   Address (for N lines, starting at current line)
  04h 1   Chunk ID (84h)
  05h 2   Number of Lines (0100h and up)
```

##### Chunk 86h: Source Code Line Numbers: Address for Line NNN (32bit)
```
  00h 4   Address (for 1 line, starting at newly assigned current line)
  04h 1   Chunk ID (86h)
  05h 4   Absolute Line Number (rather than number of lines)
```

##### Chunk 88h: Source Code Line Numbers: Start with Filename
```
  00h 4   Address (start address)
  04h 1   Chunk ID (88h=Filename)
  05h 4   First Line Number (after comments/definitions) (32bit)
  09h 1   Filename Length (LEN)
  0Ah LEN Filename (eg. "C:\path\main.c")
```

##### Chunk 8Ah: Source Code Line Numbers: End of Source Code
```
  00h 4   Address (end address)
  04h 1   Chunk ID (8Ah)
```

#### Internal Function Chunks

##### Chunk 8Ch: Internal Function: Start with Filename
```
  00h 4    Address
  04h 1    Chunk ID (8Ch)
  05h 2    Frame Pointer Register   (eg. 1Eh=R30, or 1Dh=R29)
  07h 4    Stack Frame Size         (eg. 20h, or 18h)
  0Bh 2    Return Address Register  (1Fh=R31)
  0Dh 4    Mask of saved Registers  (eg. C0000000h=R30,R31)
  11h 4    Offset to saved Registers (0 or negative) (eg. -4)
  15h 4    Line Number (32bit)
  19h 1    Filename Length (LEN1)
  1Ah LEN1 Filename (eg. "C:\path\main.c")
  xxh 1    Symbol Length (LEN2)
  xxh LEN2 Symbol (eg. "VSync")
```

##### Chunk 8Eh: Internal Function: End of Function (end of chunk 8Ch)
```
  00h 4   Address
  04h 1   Chunk ID (8Eh)
  05h 4   Line Number (32bit)
```

##### Chunk 90h: Internal Function: Block Start (opening bracket in C)
##### Chunk 92h: Internal Function: Block End (closing bracket in C)
The blocks can be nested, and local variables are defined between them.<br/>
```
  00h 4   Address
  04h 1   Chunk ID (90h/92h)
  05h 4   Line Number (relative to function start, 1=same line as function)
```

#### Overlay Chunks (in files with overlays)

##### Chunk 98h: Overlay Definition
```
  00h 4   Address
  04h 1   Chunk ID (98h)
  05h 4   Size in Bytes
  09h 4   Overlay ID
```

##### Chunk 9Ah: Overlay Select (for the following chunks)
```
  00h 4   Overlay ID (or 0=None)
  04h 1   Chunk ID (9Ah)
```

#### Class/Type Chunks

##### Chunk 94h: Type/Symbol (without Array Dimensions and Struct Name)
```
  00h 4   Offset (when used within a structure, or stack-N, or otherwise zero)
  04h 1   Chunk ID (94h)
  05h 2   Class (000Dh=Type.alias, 000Ah=Address, 0001h=Stack, 0002h=Addr)
  07h 2   Type (XX = 8bit,16bit,signed,etc.)
  09h 4   Zero, or Size in Bytes (for "memblocks")
  0xh 1   Symbol Name Length (LEN)
  0xh LEN Symbol Name (eg. "size_t")
```

##### Chunk 96h: Type/Symbol (Complex Structures/Arrays)
```
  00h 4   Offset (when used within a structure, otherwise zero)
  04h 1   Chunk ID (96h)
  05h 2   Class (02h=Array,08h=RefToStruct,0Dh=DefineAlias,66h=StructEnd)
  07h 2   Type (same as in chunk 94h)
  09h 4     Struct Size in Bytes
  0Dh 2     Array Dimensions (DIM) (0=none) ;eg. [3][4] --> 0002h
  0Fh DIM*4 Array Entries per Dimension     ;eg. [3][4] --> 00000003h,00000004h
  xxh 1     Internal Fake Name Length (LEN1) (0=none)
  xxh LEN1  Internal Fake Name  (eg. ".1fake")
  xxh 1     Symbol Name Length (LEN2)
  xxh LEN2  Symbol Name (eg. "r")
```

#### Class/Type Values

##### Class definition (in chunk 94h) (and somewhat same/similar in chunk 96h)
These look same/similar as the C\_xxx class values in COFF files.<br/>
```
  0001h = Local variable              (with Offset = negative stack offset)
  0002h = Global variable or Function (with Offset = address)
  0008h = Item in Structure           (with Offset = offset within struct)
  0009h = Incoming Function param     (with Offset = index; 0,4,8,etc.)
  000Ah = Structure start             (with Offset = zero, Size = struct size)
  000Dh = Type alias                  (with Offset = zero)
```

##### Type definition (in chunk 94h/96h)
Bit0-3 are the base type, Bit4-5, Bit6-7, Bit8-9, etc. are derived types
(0=None, 1=Pointer to, 2=Function returning, 3=Array of).<br/>
These look same/similar as the T\_xxx type values in COFF files.<br/>
```
  0000h = none
  0001h = void
  0002h = char           (8bit signed)
  0003h = short          (16bit signed)
  0004h = int            (32bit signed)
  0005h = long           (32bit signed)
  0006h = float
  0007h = double
  0008h = struct         (with name in chunk 96h, eg. ".1fake" when unnamed)
  0009h = union
  000Ah = enum
  000Bh = enum member    (with Class=0010h)
  000Ch = u_char         (8bit unsigned)
  000Dh = u_short,ushort (16bit unsigned)
  000Eh = u_int          (32bit unsigned)
  000Fh = u_long         (32bit unsigned)
  0021h = function returning void
  0024h = function returning int      (eg. main)
  0052h = pointer to pointer to char  (eg. argv)
  0038h = array of struct             (eg. GsOT)
  00F8h = 2-dimensional array of struct (eg. GsOT_TAG)
  00FCh = 2-dimensional array of u_char (eg. PACKET)
```

#### .MAP File

##### PsyQ .MAP File
The .SYM file is usually bundled with a .MAP file, which contains a
summary of the symbolic info as ASCII text (but without info on line numbers or
data types). For example:<br/>
```
    Start     Stop   Length      Obj Group            Section name
 80010000 80012D5B 00002D5C 80010000 text             .rdata
 80012D5C 800C8417 000B56BC 80012D5C text             .text
 800C8418 800CDAB7 000056A0 800C8418 text             .data
 800CDAB8 800CFB63 000020AC 800CDAB8 text             .sdata
 800CFB64 800D5C07 000060A4 800CFB64 bss              .sbss
 800D5C08 800DD33F 00007738 800D5C08 bss              .bss
```

```
  Address  Names alphabetically
 800CFE80 ACE_amount
 800CFB94 AIMenu
 800CDE5C AXIS_LENGTH
 8005E28C AddClippedTri
 8005DFEC AddVertex
 ...
```

```
  Address  Names in address order
 00000000 _cinemax_obj
 00000000 _cinemax_header_org
 00000000 _cinemax_org
 00000000 _mcardx_sbss_size
 00000000 _mcardx_org
 ...
```
