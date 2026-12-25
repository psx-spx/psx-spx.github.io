#   CDROM Functions
#### General File Functions
CDROMs are basically accessed via normal file functions, with device name
"cdrom:". This is an abbreviation for "cdrom0:", but the port number is
ignored.<br/>
[File Functions](file-functions.md#file-functions)<br/>
[File Execute and Flush Cache](file-execute-and-flush-cache.md#file-execute-and-flush-cache)<br/>
Before starting the boot executable, the BIOS automatically calls _96_init(), so
the game doesn't need to do any initializations before using CDROM file
functions.<br/>

#### Absent CD-Audio Support
The Kernel doesn't include any functions for playing Audio tracks. Also,
there's no BIOS function for setting the XA-ADPCM file/channel filter values.
So CD Audio can be used only by directly programming the CDROM I/O ports.<br/>

#### Asynchronous CDROM Access
The normal File functions always use synchronous access for CDROM, ie. the
functions wait until all data is transferred. Unlike for memory cards,
accessmode.bit15 cannot be used to activate asynchronous cdrom access.<br/>
However, one can read files in asynchronous fashion via CdGetLbn,
CdAsyncSeekL, and CdAsyncReadSector. CDROM files are non-fragmented, so they
can be read simply from incrementing sector numbers.<br/>

#### A(A4h) - CdGetLbn(filename)
`int CdGetLbn(/* ? */ const char *filename);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument, int return.<br/>
Returns the first sector number used by the file, or -1 in case of error.<br/>
BUG: The function accidentally returns -1 for the first file in the directory.
That isn't much of a problem, since the first file should be a dummy entry for
the current or parent directory or so.<br/>
BUG: If the file is not found, then the function accidentally returns the word
at [A00091DCh] (rather than -1). The BIOS clears that word on boot and does not
use it, so the return value is usually 0.<br/>
The filename must be given without device name, in uppercase, and with version
suffix (eg. "\PATH\FILE.EXT;1"). The return value for the root directory ("\") is
the same as if the file is not found.<br/>
Caution: Like open, the function changes the position of a firstfile2/nextfile
search.<br/>

#### A(A5h) - CdReadSector(count,sector,buffer)
`int CdReadSector(int count, int sector, void *buffer);`<br/>
Reads &lt;count\> sectors, starting at &lt;sector\>, and writes data to
&lt;buffer\>. The read is done in mode=80h (double speed, 800h-bytes per
sector). The function waits until all sectors are transferred, and does then
return the number of sectors (ie. count), or -1 in case of error.<br/>
If the seek fails (eg. with an empty drive), it does ten tries, and calls
SystemError("D",0Ch) after each of them, and once more before returning -1. With
count=0, it calls SystemError once. So the function does actually return -1 only if
the program has replaced A(A1h), otherwise it hangs. The same applies to open,
firstfile2, and cd with an empty drive.<br/>

#### A(A6h) - CdGetStatus()
`int CdGetStatus(void);`<br/>
Retrieves the cdrom status via CdAsyncGetStatus(dst). See there for details,
especially for cautions on the door-open flag. The function waits until the
event indicates completion, and then returns the status byte (or -1 in case of
error).<br/>

#### A(78h) - CdAsyncSeekL(src)
`int CdAsyncSeekL(uint8_t *src);`<br/>
Issues Setloc and SeekL commands. The parameter (src) is a pointer to a 3-byte
sector number (MM,SS,FF) (in BCD format).<br/>
The function returns 0=failed (if another command is still in progress), or
1=okay. Completion is indicated by events
(class=F0000003h, and spec=20h, or 8000h).<br/>

#### A(7Ch) - CdAsyncGetStatus(dst)
`int CdAsyncGetStatus(uint8_t *dst);`<br/>
Issues a GetStat command. The parameter (dst) is a pointer to a 1-byte location
that receives the status response byte.<br/>
The function returns 0=failed (if another command is still in progress), or
1=okay. Completion is indicated by events
(class=F0000003h, and spec=20h, or 8000h).<br/>
Caution: The command acknowledges the door-open flag, but doesn't automatically
reload the path table, which is required if a new disk is inserted. If the
door-open flag was set, one should call a function that forcefully loads the
path table (like cd).<br/>

#### A(7Eh) - CdAsyncReadSector(count,dst,mode)
`int CdAsyncReadSector(int count, void *dst, uint32_t mode);`<br/>
Issues SetMode and ReadN (when mode.bit8=0), or ReadS (when mode.bit8=1)
commands. count is the number of sectors to be read, and dst is the destination
address in RAM. mode.bit0-7 are passed as parameter to the SetMode command, and
mode.bit8 is the ReadN/ReadS flag. The sector size (for DMA) depends on the mode
value: 918h-bytes (bit4=1, bit5=X), 924h-bytes (bit4=0, bit5=1), or 800h-bytes
(bit4,5=0).<br/>
Before CdAsyncReadSector, the sector number should be set via
CdAsyncSeekL(src).<br/>
The function returns 0=failed, or 1=okay. It fails if count is zero or negative,
or if another command is still in progress. Completion is indicated by events
(class=F0000003h, and spec=20h=completed, 80h=reached data end, or
8000h=error).<br/>

#### A(81h) - CdAsyncSetMode(mode)
`int CdAsyncSetMode(uint32_t mode);`<br/>
Similar to CdAsyncReadSector (see there for details), but issues only the
SetMode command, without any following ReadN/ReadS command.<br/>

#### A(94h) - CdromGetInt5errCode(dst1,dst2)
`void CdromGetInt5errCode(uint8_t *dst1, uint8_t *dst2);`<br/>
Returns the first two response bytes from the most recent INT5 error:
[dst1]=status, [dst2]=errorcode. The BIOS doesn't reset these values in case of
successful completion, so the values are quite useless.<br/>

#### A(54h) or A(71h) - \_96\_init()
`void _96_init(void);`<br/>
Installs the CDROM events and IRQ handlers again after \_96\_remove, and returns
with interrupts enabled.<br/>
<a id="a56h-or-a72h-_96_remove-does-not-work-due-to-sysdeqintrp-bug"></a>

#### A(56h) or A(72h) - \_96\_remove()
`void _96_remove(void);`<br/>
Closes the five CDROM events that \_96\_init has opened, and removes the CDROM IRQ
handlers with DequeueCdIntr. The function
calls EnterCriticalSection, but not ExitCriticalSection, so it returns with
interrupts disabled.<br/>
#### A(90h) - CdromIoIrqFunc1()
`int CdromIoIrqFunc1(void);`<br/>
#### A(91h) - CdromDmaIrqFunc1()
`int CdromDmaIrqFunc1(void);`<br/>
#### A(92h) - CdromIoIrqFunc2()
`void CdromIoIrqFunc2(int v);`<br/>
#### A(93h) - CdromDmaIrqFunc2()
`void CdromDmaIrqFunc2(int v);`<br/>
#### A(95h) - CdInitSubFunc()  ;subfunction for _96_init()
`int CdInitSubFunc(void);`<br/>
Returns 1=okay, or 0=failed.<br/>
#### A(9Eh) - SetCdromIrqAutoAbort(type,flag)
`int SetCdromIrqAutoAbort(int type, int flag);`<br/>
Selects what the BIOS does after processing a CDROM IRQ (type=0) or CDROM DMA
IRQ (type=1). With flag=1 (default) it acknowledges the IRQ in I\_STAT and calls
ReturnFromException. With flag=0 it does neither, so the other handlers in the
priority chains see the IRQ, too. Returns the old flag.<br/>
#### A(A2h) - EnqueueCdIntr()  ;with prio=0 (fixed)
`void EnqueueCdIntr(void);`<br/>
<a id="aa3h-dequeuecdintr-does-not-work-due-to-sysdeqintrp-bug"></a>

#### A(A3h) - DequeueCdIntr()
`void DequeueCdIntr(void);`<br/>
Internally used CDROM functions for initialization and IRQ handling.<br/>
