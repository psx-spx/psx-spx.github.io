#   File Execute and Flush Cache
#### A(41h) - LoadTest(filename, headerbuf)
`int LoadTest(const char *filename, /* ? */ void *headerbuf);`<br/>
Loads the 800h-byte exe file header to an internal sector buffer, and does then
copy bytes [10h..4Bh] of that header to headerbuf[00h..3Bh]. Returns 1=okay, or
0=failed (file not found, or smaller than 800h bytes), headerbuf is left unchanged
in that case.<br/>

#### A(42h) - Load(filename, headerbuf)
`int Load(const char *filename, /* ? */ void *headerbuf);`<br/>
Same as LoadTest (see there for details), but additionally loads the body
of the executable (using the size and destination address in the file header),
and does call FlushCache. The exe can be then started via Exec (this isn't
done automatically by Load). Unlike "LoadExec", the
"Load/Exec" combination allows the new exe file to return
to the old exe file (instead of restarting the boot executable).<br/>
Returns 1=okay, or 0=failed (file not found, or header not readable).<br/>
BUG: Doesn't check for errors when reading the body, it returns 1 in that case,
too.<br/>
BUG: Uses the unstable FlushCache function (see there for details).<br/>

#### A(43h) - Exec(headerbuf, param1, param2)
`int Exec(/* ? */ void *headerbuf, /* ? */ int param1, /* ? */ char **param2);`<br/>
Can be used to start a previously loaded executable. The function saves
R16,R28,R30,SP,RA in the reserved region of headerbuf (rather than on stack). It
zerofills the memfill region specified in headerbuf (with the size rounded up to a
multiple of 4), which is more or less slow.
It reads the stack base and offset values and sets SP and FP to base+offset (or
leaves them unchanged if base=0). It reads the GP value from headerbuf and sets
GP to that value. Then it calls the executable's entrypoint, with param1 and
param2 passed in r4,r5.<br/>
If the executable returns, then R16,R28,R30,SP,RA are restored from headerbuf,
and the function returns with r2=1. The executable must return with R16
unchanged, because the function uses it as pointer to headerbuf.<br/>

#### A(51h) - LoadExec(filename, stackbase, stackoffset)
`void LoadExec(const char *filename, uint32_t stackbase, uint32_t stackoffset);`<br/>
In short, this function loads and executes the specified file. Thereafter, it
tries to reload and restart the boot executable.<br/>
Part1: Takes a copy of the filename, with some adjustments. Everything up to the
first ":" or 00h byte is copied as is. That is the device name, if it does
exist, or otherwise the whole path\filename.ext;ver. The remaining characters
are copied and converted to uppercase. That is the path\filename.ext;ver part,
or none if the device name didn't exist. Finally, the function checks if a ";"
exists (ie. the version suffix). If there's none, then it appends ";1" as
default version.<br/>
CAUTION: The BIOS allocates ONLY 28 bytes on stack for the copy of the filename.
That region is followed by 4 unused bytes, so the maximum length would be 32
bytes (31 characters plus EOL), eg. "device:\pathname\filename.ext;1",00h.<br/>
Part2: Enables IRQs via ExitCriticalSection, and memorizes the stack base/offset
values from the previously loaded executable. That should have been the boot
executable, unless LoadExec was used in nested fashion. The function then uses
Load to load the desired file, replaces the stack base/offset values in its
headerbuf by the LoadExec parameter values, and executes it via
Exec(headerbuf,1,0).<br/>
Part3: If the exefile returns, or if it couldn't be loaded, then the function
tries to reload the boot file, without success. It enables IRQs via
ExitCriticalSection, loads the boot file via Load, replaces the stack
base/offset values in its headerbuf by the values memorized in Part2, and then
executes the boot file via Exec(headerbuf,1,0). The memorized values should be
the boot executable's values from SYSTEM.CNF, unless LoadExec was nested as
described in Part2.<br/>
Part4: If the boot file returns, or if it couldn't be loaded, then the function
locks up in a "JMP $" endless loop. Normally, returning from the boot exe causes
SystemError("B",38Ch). After using LoadExec, this functionality is replaced by
the "JMP $" lockup.<br/>
BUG: Uses the unstable FlushCache function (see there for details).<br/>
BUG: Part3 accidentally treats the first 4 characters of the exename as memory
address (causing an invalid memory address exception on address 6F726463h, for
"cdrom:filename.exe"). That happens already when Part3 tries to display the name
via printf, so the reload and Part4 are never reached.<br/>

#### A(9Ch) - SetConf(num\_EvCB, num\_TCB, stacktop)
`void SetConf(int num_EvCB, int num_TCB, void *stacktop);`<br/>
Changes the number of EvCBs and TCBs, and the stacktop. These values are usually
initialized from the settings in the SYSTEM.CNF file, so using this function
usually shouldn't be required.<br/>
The function deallocates all old ExCBs, EvCBs, TCBs. All Exception handlers,
Events, and Threads (except the current one) are lost. All other memory that may
have been allocated via alloc\_kernel\_memory(size) is deallocated, too. The
function then allocates the new control blocks, and enqueues the default
handlers. Despite the changed stacktop, the current stack pointer is kept
intact, and the function returns to the caller.<br/>

#### A(9Dh) - GetConf(num\_EvCB\_dst, num\_TCB\_dst, stacktop\_dst)
`void GetConf(int *num_EvCB_dst, int *num_TCB_dst, void **stacktop_dst);`<br/>
Returns the number of EvCBs, TCBs, and the initial stacktop. There's no return
value in the R2 register. Instead, the three 32bit return values are stored at
the specified "dst" addresses.<br/>

#### A(44h) - FlushCache()
`void FlushCache(void);`<br/>
Flushes the Code Cache, so opcodes are ensured to be loaded from RAM. This is
required when loading program code via DMA (ie. from CDROM), as the cache
controller apparently doesn't notice changes to RAM that are caused by DMA. The
Load and LoadExec functions automatically call FlushCache, so FlushCache is
required only when loading program code via "read" or via "CdReadSector".<br/>
FlushCache may be also required when relocating or modifying program code by
software. The cache controller doesn't seem to notice modifications to memory
mirrors. For example, patching the exception handler at 80000080h seems to work
without FlushCache, but patching the same bytes at 00000080h doesn't.<br/>
Note: FlushCache isn't required for regions that contain data, as the PSX
doesn't use its Data Cache as a cache. That cache is misused as Fast RAM, mapped
to a fixed memory region which isn't accessible by DMA.<br/>
BUG: The FlushCache function contains four opcodes that use the k0
register without having IRQs disabled at that time (an IRQ between the first two
even causes a jump to a wrong address). If an IRQ occurs during
those opcodes, then the k0 value gets destroyed by the exception handler,
causing FlushCache to get trapped in an endless loop.<br/>
One workaround would be to disable all IRQs before calling FlushCache. However,
the BIOS internally calls the function without IRQs disabled. That applies
to:<br/>
```
  load_file  A(42h)
  load_exec  A(51h)
  add_device B(47h) (and all "add_xxx_device" functions)
  init_card  B(4Ah)
  and by intro/boot code
```
For load\_file/load\_exec, IRQ2 (cdrom) and IRQ3 (dma) need to be enabled, so
the "disable all IRQs" workaround cannot be used for those functions. However,
one can/should disable as many IRQs as possible, ie. everything except
IRQ2/IRQ3, and all DMA interrupts except DMA3 (cdrom).<br/>

#### Executable Memory Allocation
Load and LoadExec simply load the file to the address specified in the exe
file header. They do not verify whether that memory is (or isn't) allocated via
malloc, whether it is used by the boot executable or by the kernel, or whether
it contains RAM at all.<br/>
When using the "malloc" function combined with loading exe files, it may be
recommended not to pass all memory to InitHeap, ie. to keep a memory region
reserved for loading executables.<br/>

#### Note
For more info about EXE files and their headers, see<br/>
[CDROM File Formats](../cdr/cdromfileformats/index.md)<br/>
