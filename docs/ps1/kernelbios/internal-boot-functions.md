#   Internal Boot Functions
#### A(45h) - init\_a0\_b0\_c0\_vectors
`void init_a0_b0_c0_vectors(void);`<br/>
Copies the three default four-opcode handlers for the A(NNh),B(NNh),C(NNh)
functions to 000000A0h..000000CFh.<br/>

#### C(07h) - InstallExceptionHandlers()  ;destroys/uses k0/k1
`void InstallExceptionHandlers(void);`<br/>
Copies the default four-opcode exception handler to the exception vector at
80000080h..8000008Fh. It also copies the same opcodes to 80000000h..8000000Fh,
for an unknown reason.<br/>

#### C(08h) - SysInitMemory(addr,size)
`void SysInitMemory(void *addr, size_t size);`<br/>
Initializes the address (A000E000h) and size (2000h) of the allocate-able Kernel
Memory region. Like InitHeap, it also forgets all memory blocks which have been
allocated via B(00h). Other addresses work, too. SetConf changes the region back to
the default.<br/>

#### C(09h) - SysInitKernelVariables()
`void SysInitKernelVariables(void);`<br/>
Zerofills the Kernel variables at [00007460h..0000891Fh], or at
[00007450h..0000893Fh] in BIOS v1.0 to v2.0.<br/>
Note: During the boot process, BIOS v2.1 and up accidentally overwrite the first
opcode of this function (by the last word of the A0h table). Thereafter, this
function won't work anymore, nor would it be of any use.<br/>

#### C(12h) - InstallDevices(ttyflag)
`void InstallDevices(int ttyflag);`<br/>
Initializes the size and address of the File and Device Control Blocks (FCBs
and DCBs). Adds the TTY device by calling "KernelRedirect(ttyflag)", and the
CDROM and Memory Card devices by calling "AddCDROMDevice()" and
"AddMemCardDevice()".<br/>

#### C(1Ch) - AdjustA0Table()
`void AdjustA0Table(void);`<br/>
Copies the B(32h..3Bh) and B(3Ch..3Fh) function addresses to A(00h..09h) and
A(3Bh..3Eh). Apparently Sony's compiler/linker can't insert the addresses in
the A0h table directly at compilation time, so this function is used to insert
them during execution of the boot code.<br/>
