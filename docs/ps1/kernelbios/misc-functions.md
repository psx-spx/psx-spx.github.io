#   Misc Functions
#### A(2Fh) - rand()
`int rand(void);`<br/>
Advances the random generator as "x=x\*41C64E6Dh+3039h" (aka plus 12345
decimal), and returns a 15bit random value "R2=(x/10000h) AND 7FFFh".<br/>

#### A(30h) - srand(seed)
`void srand(uint32_t seed);`<br/>
Changes the current 32bit value of the random generator.<br/>

#### A(B4h) - GetSystemInfo(index)  ;not supported by old CEX-1000 version
`uint32_t GetSystemInfo(int index);`<br/>
Returns a word, halfword, or string, depending on the selected index value:<br/>
```
  00h      Get Kernel BCD Date       (eg. 19951204h) (YYYYMMDDh)
  01h      Get Kernel Flags or so    (usually/always 000000003h)
  02h      Get Kernel Version String (eg. "CEX-3000/1001/1002 by K.S.",0)
  03h      Get whatever halfword     (usually 0)    ;PS2: returns cop0r15
  04h      Get whatever halfword     (usually 0)
  05h      Get RAM Size in kilobytes (usually 2048) ;=[00000060h] SHL 10
  06h      Get arcade board flag     (usually 0)
  07h      Get VRAM Size in kilobytes (usually 400h)
  08h      Get whatever halfword     (usually 0)
  09h      Get SPU RAM Size in kilobytes (usually 200h)
  0Ah..0Bh Get whatever halfwords    (usually 0,0)
  0Ch..0Dh Get whatever halfwords    (usually 1,1)
  0Eh      Get non-arcade flag       (usually 1)
  0Fh      N/A (returns zero) ;PS2: returns 0000h (effectively = same as zero)
  10h..FFFFFFFFh Not used (returns zero)
```
The Date/Version refer to the Kernel, in the first half of the BIOS. The Intro
and Bootmenu, in the second half of the BIOS, may have a different version.
There's no function to retrieve info on that portion. However, a version string
for it can usually be found at BFC7FF32h (eg. "System ROM Version 4.5 05/25/00
E",0). In many BIOS versions, but not in all, the last letter of that string
indicates the region. The old SCPH1000 does not include that version string at
all.<br/>
The old CEX-1000 kernel lacks this function. LIBETC's GetSystemInfo works
around that:<br/>

- If the word at 000004D0h is nonzero, it is called instead.
- Otherwise the words at BFC00000h..BFC0457Fh are summed. If the sum is
  4A20382Ch, the library answers by itself, as shown below. Any other sum
  returns -1.

```
  index 0/1            from [BFC00100h/104h]
  index 2              the pointer BFC00129h
  index 3              cop0r15 AND FFh
  index 5              [00000060h] SHL 10
  index 4 and 06h..0Eh from a hardcoded table of the usual values above
```

#### B(56h) - GetC0Table()
`void *GetC0Table(void);`<br/>
#### B(57h) - GetB0Table()
`void *GetB0Table(void);`<br/>
Retrieves the address of the jump lists for B(NNh) and C(NNh) functions, which
allows patching entries in those lists. However, the BIOS often jumps directly to
the function addresses, rather than indirectly via the list, so patching may
have little effect in such cases.<br/>
There's no function to retrieve the address of the A(NNh) jump list. However,
that list is at 00000200h in all retail BIOS versions from v1.0 to v4.5.<br/>

#### A(31h) - qsort(base, nel, width, callback)
`void qsort(void *base, size_t nel, size_t width, int (*callback)(const void *, const void *));`<br/>
Sorts an array, using a very slow implementation of the "quick sort"
algorithm. The parameters are:<br/>

- base is the address of the array.
- nel is the number of elements in the array.
- width is the size in bytes of each element.
- callback is a function that receives pointers to two elements which need to be
  compared. It should return zero if the elements are identical, or a
  positive/negative number to indicate which element is bigger.

The qsort function rearranges the contents of the array: depending on the
callback result, it may swap the contents of the two elements. It doesn't swap
them directly, but stores one of the elements temporarily on the heap. So qsort
works only if the heap was initialized with InitHeap, and only if "width" bytes
are free. There's no return value.<br/>

#### A(35h) - lsearch(key, base, nel, width, callback)
`void *lsearch(const void *key, void *base, int nel, size_t width, int (*callback)(const void *, const void *));`<br/>
#### A(36h) - bsearch(key, base, nel, width, callback)
`void *bsearch(const void *key, void *base, int nel, size_t width, int (*callback)(const void *, const void *));`<br/>
Searches for an element in an array. key is the pointer to the searched element,
the other parameters are the same as for "qsort".<br/>
"lsearch" performs a slow linear search in an unsorted array, by simply comparing
one array element after another.<br/>
"bsearch" assumes that the array contains sorted elements (eg. via qsort). This
allows it to skip some elements, and to jump back and forth in the array, until
it has found the desired element, or the location where it would be if it were in
the array.<br/>
Both functions return the address of the element, or 0 if it wasn't found.<br/>
The callback parameters are callback(key,element) for lsearch, but
callback(element,key) for bsearch.<br/>
BUG: bsearch finds only some of the elements, and may also compare (and return)
the nonexistent element [nel] after the end of the array (tested with
nel=0..9):<br/>
```
  nel   elements that can be found (assuming that all are different)
  0     none (but 0, which is after the end of the array)
  1     0 (and 1)
  2     0 (and 2)
  3     0,2 (and 3)
  4     0,3 (and 4)
  5     0,3 (and 5)
  6     0,4 (and 6)
  7     0,4,6 (and 7)
  8     0,5,7 (and 8)
  9     0,5,8 (and 9)
```
For all other elements, it returns 0. Do not use it.<br/>

#### C(19h) - \_ioabort(txt1,txt2)
`void _ioabort(const char *txt1, const char *txt2);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): two arguments, no return value. nugget's `syscall_ioabort` declares a single string and an int return, which the retail code does not match.<br/>
Displays the two strings on the TTY, then executes _ioabort\_raw(1), see there
for more details. In some cases the BIOS accidentally passes garbage instead of
the 2nd string.<br/>

#### A(B2h) - _ioabort\_raw(param)  ;not supported by old CEX-1000 version
`void _ioabort_raw(int param);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument, and the function never returns (it ends in longjmp). nugget declares an int return, which the retail code never produces.<br/>
Executes "longjmp(ioabortbuffer,param)". Internally used to recover from
failed I/O operations, param should be nonzero to notify the setjmp caller
that the abort has occurred.<br/>

#### A(13h) - setjmp(buf)
`int setjmp(struct JmpBuf *buf);`<br/>
This is a somewhat incomplete implementation of posix's setjmp, by storing the ABI-saved CPU registers in the specified buffer (30h bytes):<br/>
```
  00h 4    r31 (ra) (aka caller's pc)
  04h 4    r29 (sp)
  08h 4    r30 (fp)
  0Ch 4x8  r16..r23
  2Ch 4    r28 (gp)
```
That type of buffer can be used with "_ioabort", "longjmp", and also
"HookEntryInt(addr)".<br/>
The "setjmp" function returns 0 when called directly. However, it may return
again, to the same return address and the same stack pointer, with another return
value. That value should usually be non-zero, to indicate that the state has been
restored. For example, \_ioabort passes 1 as return value.<br/>
A compliant setjmp implementation should also save the state of cop0 and cop2.
This one doesn't, which makes it slightly unsuitable for a typical coroutine
system implementation.<br/>

#### A(14h) - longjmp(buf, param)
`void longjmp(struct JmpBuf *buf, int param);`<br/>
Restores the R16-R23,GP,SP,FP,RA registers from a previously recorded jmp_buf
buffer, and "returns" to that new RA address, rather than to the caller of the
longjmp function. The "param" value is passed as "return value" to the code at
RA, ie. usually to the caller of the original setjmp call.<br/>
Unlike in a conformant longjmp implementation, the "param" value won't be clamped
to 1 if you pass 0 to it. setjmp returns 0 on the first call, so the caller of
longjmp must take care that "param" is non-zero. Otherwise the callsite of setjmp
can't tell the first call from a rollback. See setjmp for further details.<br/>

#### A(53h) - set\_ioabort\_handler(src)  ;PS2 only  ;PSX: SystemError
`/* ? */ void set_ioabort_handler(/* ? */ void *src);`<br/>
The retail BIOS (SCPH-7001 v4.1) has no handler for this entry, only a stub that re-enters the A0 vector with t1=53h, so the prototype above is the PS2 form and is unchecked.<br/>
Normally the _ioabort handler is changed only internally during booting. With
this new function, games can install their own \_ioabort handler. src is a pointer
to a 30h-byte "savestate" structure, which will be copied to the actual \_ioabort
structure.<br/>

#### A(06h) or B(38h) - exit(exitcode)
`void exit(int exitcode);`<br/>
Terminates the program and returns control to the BIOS, which then locks itself
up via A(3Ah) _exit. Before that, it closes all files, and opens std\_in and
std\_out again. _exit is called through the A(NNh) jump list with the same
exitcode, so a program can patch that entry to get control back.<br/>

#### A(A0h) - \_boot()
`void _boot(void);`<br/>
Performs a warmboot (resets the kernel and reboots from CDROM). It differs from
the normal coldboot procedure as follows:<br/>

- It doesn't display the "&lt;S\>" and "PS" intro screens, and doesn't verify the
  "PS" logo in the ISO System Area.
- It doesn't enter the bootmenu, even if the disk drive is empty, or if it
  contains an Audio disk.
- It doesn't reload the SYSTEM.CNF file. So the function works only if the same
  disk is still inserted, or another disk with identical SYSTEM.CNF, such as
  Disk 2 of the same game.

#### A(B5h..BFh) B(11h,24h..29h,2Ch..31h,5Eh..FFh) C(1Eh..7Fh) - N/A - Jump 0
These functions jump to address 00000000h. That address usually contains a copy
of the exception handler (ie. same as at address 80000080h). However, since
there's no return address stored in the EPC register, the functions will likely
crash when returning from the exception handler.<br/>
BIOS v1.0 to v2.0 also have nothing at A(AFh..B4h), so these jump to 00000000h,
too.<br/>

#### A(57h..5Ah,73h..77h,79h..7Bh,7Dh,7Fh..80h,82h..8Fh,B0h..B1h,B3h), and
#### C(0Eh..11h,14h) - N/A - Returns 0
No function. Simply returns with r2=00000000h.<br/>
Reportedly, A(85h) is CdStop. That is wrong for all retail BIOS versions from v1.0
to v4.5: there it is one of these empty functions.<br/>

#### SYS(00h) - NoFunction()
No function. Simply returns without changing any registers or memory locations,
except that the exception handler destroys k0.<br/>

#### SYS(04h..FFFFFFFFh) - calls DeliverEvent(F0000010h,4000h)
These are syscalls with an invalid function number in R4. They are handled by
issuing DeliverEvent(F0000010h,4000h). Thereafter, the syscall returns to the
main program (ie. it doesn't cause a SystemError).<br/>

#### A(3Ah) - \_exit(exitcode)
`void _exit(int exitcode);`<br/>
#### A(40h) - SystemErrorUnresolvedException()
`int SystemErrorUnresolvedException(void);`<br/>
#### A(A1h) - SystemError(type,errorcode) ;type "B"=Boot,"D"=Disk
`void SystemError(int type, int errorcode);`<br/>
These are used "SystemError" functions. The functions are repeatedly jumping to
themselves, causing the system to hang. Possibly useful for debugging software
which may hook those functions.<br/>
A(40h) is called through the A(NNh) jump list, after the event
(class=F0000010h, spec=1000h) was delivered. A patched function finds the address of
the instruction at [TCB+88h], and can add 4 to that value to go on after it. It may
call ReturnFromException. If it returns, then the exception handler goes on with
the priority 1..3 chains and the HookEntryInt function (the return value is ignored).
Either way, the program then continues with all registers except k0
unchanged.<br/>

#### A(4Fh,50h,52h,53h,9Ah,9Bh) B(1Ah..1Fh,21h..23h,2Ah,2Bh,52h,5Ah) C(0Bh) - N/A
These are additional "SystemError" functions, but they are never used. The
functions are repeatedly jumping to themselves, causing the system to hang.<br/>

#### BRK(1C00h) - Division by zero (commonly checked/invoked by software)
#### BRK(1800h) - Division overflow (-80000000h/-1, sometimes checked by software)
The CPU does not generate any exceptions upon divide overflows. Because of that,
the Kernel code and many games commonly check by software if the divider is zero
and, if so, execute a BRK 1C00h opcode. The default BIOS exception handler
doesn't handle BRK exceptions. It simply redirects them to
SystemErrorUnresolvedException().<br/>
