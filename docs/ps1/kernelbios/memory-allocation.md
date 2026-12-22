#   Memory Allocation
#### A(33h) - malloc(size)
`void *malloc(size_t size);`<br/>
Allocates size bytes on the heap, and returns the memory handle (aka the
address of the allocated memory block). The address of the block is guaranteed
to be aligned to 4-byte memory boundaries. Size is rounded up to a multiple of
4 bytes. The address may be in KUSEG, KSEG0, or KSEG1, depending on the address
passed to InitHeap.<br/>
Caution: The BIOS tries to initialize the heap size to 0 bytes. Actually, it
accidentally overwrites that initial setting by garbage during relocation. So
any call to malloc crashes with a bus error, unless InitHeap has been used to
initialize the address/size of the heap (taken from the BIOS code, not
tested).<br/>
If there is no room left, malloc returns 0 (last block of the heap is free, or
nothing was allocated yet) or FFFFFFFFh (last block is in use), so check for
both.<br/>

#### A(34h) - free(buf)
`void free(void *buf);`<br/>
Deallocates the memory block. There's no return value, and no error checking.
The function simply sets [buf-4]=[buf-4] OR 00000001h, so if buf is an invalid
handle it may destroy memory at [buf-4], or trigger a memory exception (for
example, when buf=0).<br/>

#### A(37h) - calloc(sizx, sizy)     ;SLOW!
`void *calloc(size_t sizx, size_t sizy);`<br/>
Allocates xsiz\*ysiz bytes by calling malloc(xsiz\*ysiz), and, unlike malloc, it
does additionally zerofill the memory via SLOW "bzero" function. Returns the
address of the memory block (or zero if failed).<br/>

#### A(38h) - realloc(old\_buf, new\_size)   ;SLOW!
`void *realloc(void *old_buf, size_t new_size);`<br/>
If "old\_buf" is zero, executes malloc(new\_size), and returns r2=new\_buf (or
0=failed). Else, if "new\_size" is zero, executes free(old\_buf), and returns
r2=garbage. Else, if the block is already big enough, shrinks it in place, and
returns r2=old\_buf. Else, tries to grow it in place (see below), and returns
r2=old\_buf. If that fails, executes malloc(new\_size),
bcopy(old\_buf,new\_buf,new\_size), and free(old\_buf), and returns
r2=new\_buf (or 0=failed, with old\_buf still allocated).<br/>
BUG: Growing in place adds the size of each free block behind old\_buf, but not
the 4 bytes of its header, so the kernel then looks for the next header at the
wrong place, and the heap is broken. That happens even if there is not enough room
and the block is moved after all.<br/>
BUG: The last block of the heap can also grow into memory that was never allocated
(only if about four times the added size is left there, or if 2 words or less are
left: then it grows by any size, past the end of the heap), but malloc is not told
about it: the next malloc that needs more of the heap writes into the grown
block, and may run off the end of the heap and crash.<br/>
BUG: malloc may return FFFFFFFFh when it fails (see there), and realloc takes that
for a valid address: it copies the block there, and crashes.<br/>
Caution: The bcopy function is SLOW. When realloc moves the block, it
accidentally copies "new\_size" bytes from old\_buf. So, if the old\_size was
smaller than new\_size, then it copies garbage data, too. In worst case, if the
copy exceeds the top of the 2MB RAM region, it may crash with a locked memory
exception. That would happen only if SetMem(2) was used to restrict RAM to
2MBs.<br/>

#### A(39h) - InitHeap(addr, size)
`void InitHeap(void *addr, size_t size);`<br/>
Initializes the address and size of the heap. The BIOS does not automatically do
this, so, before using the heap, InitHeap must be called by software. Usually,
the heap would be the memory region between the end of the boot executable, and
the bottom of the executable's stack. InitHeap can be also used to deallocate
all memory handles. For example, when a new exe file has been loaded, it may use
InitHeap to deallocate all old memory.<br/>
The heap is used only by malloc/realloc/calloc/free, and by the "qsort"
function.<br/>

#### Heap layout
```
  000h 4     Header (size of the data in bytes, a multiple of 4, plus Bit0: 1=Free)
  004h ..    Data   (this is the address that malloc returns)
```
The blocks follow each other from the start of the heap. The last one is followed by
the end marker FFFFFFFEh. The memory above it is not in any block yet.<br/>
malloc starts to search at the block that it used last, goes around once, and takes
the first free block that is big enough. If there is none, it adds a block at the end
marker. free only sets Bit0. Free blocks next to each other are merged later, when
malloc or realloc come across them.<br/>
BUG: The size passed to InitHeap does not count the end marker, so the marker can end
up in the first word behind the heap. From then on, a malloc that needs more room gets
it behind the heap: as much as the whole heap size, or the requested size if that is
bigger. It then overwrites whatever is there.<br/>
BUG: If the first malloc after InitHeap fails, then the heap gets 4 bytes smaller.<br/>
BUG: If the heap has only 0 to 7 bytes, then malloc returns memory behind the heap,
each time it is called. With 4 to 7 bytes, the first call fails. All that applies only
if malloc(0) is not used.<br/>

#### B(00h) - alloc\_kernel\_memory(size)
`void *alloc_kernel_memory(unsigned size);`<br/>
#### B(01h) - free\_kernel\_memory(buf)
`void free_kernel_memory(void *buf);`<br/>
Same as malloc/free (the code and its bugs are the same, with variables of its own),
but, instead of the heap, manages the 8kbyte control block
memory at A000E000h..A000FFFFh. This region is used by the kernel to allocate
ExCBs (4x08h bytes), EvCBs (N\*1Ch bytes), TCBs (N\*0C0h bytes), and the process
control block (1x04h bytes). Unlike the heap, the BIOS does automatically
initialize this memory region via SysInitMemory(addr,size), and does
automatically allocate the above data (where the number of EvCBs and TCBs is as
specified in the SYSTEM.CNF file). Note: FCBs and DCBs are located elsewhere,
at fixed locations in the kernel variables area.<br/>

#### Scratchpad Note
The kernel doesn't include any allocation functions for the scratchpad (nor do
any kernel functions use that memory area), so the executable can freely use
the "fast" memory at 1F800000h..1F8003FFh.<br/>

#### A(9Fh) - SetMem(megabytes)
`void SetMem(int megabytes);`<br/>
Changes the effective RAM size by manipulating bits 8-10 of DRAM\_CTRL
(1F801060h), and additionally stores the size in megabytes in RAM at 00000060h.
There are two known variants of this function:<br/>

- the one found in retail and devkit kernels, which only supports setting the
  size to 2 or 8MB (single bank). Other sizes are ignored by the retail version.
  BIOS versions 1.0 to 2.0 store 0880h or 0B80h in DRAM\_CTRL instead of changing
  bits 8-10 (seen in their code);
- the one used in arcade kernels, which additionally supports 4 and 16MB (as
  2x2MB and 2x8MB respectively).

The values written to DRAM\_CTRL assume bit 11 is already set and will be
incorrect otherwise.<br/>
Note: The retail BIOS bootcode accidentally sets the RAM value to 2MB (which is
the correct physical memory size), but initializes the I/O port to 8MB (which
mirrors the physical 2MB within that 8MB region), so the initial values don't
match up with each other.<br/>
Caution: Applying the correct size of 2MB may cause the "realloc" function to
crash (that function may accidentally access memory above 2MB).<br/>
