#   Thread Functions
#### B(0Eh) - OpenTh(reg\_PC,reg\_SP\_FP,reg\_GP)
`int OpenTh(uint32_t reg_PC, uint32_t reg_SP_FP, uint32_t reg_GP);`<br/>
Searches for a free TCB, marks it as used, and stores the initial program
counter (PC), global pointer (GP aka R28), stack pointer (SP aka R29), and frame
pointer (FP aka R30). The same value is used for SP and FP. All other registers
are left uninitialized, eg. they may contain values from an older closed thread.
That includes the SR register, see note.<br/>
The return value is the new thread handle (in range FF000000h..FF000003h,
assuming that 4 TCBs are allocated) or FFFFFFFFh if there's no free TCB. The
function returns to the old current thread. Use "ChangeTh" to switch to the new
thread.<br/>
Note: The desired max number of TCBs can be specified in the SYSTEM.CNF boot
file. The usual setting is "TCB = 4": one initially used for the boot executable,
plus 3 free threads.<br/>

<a id="bug-unitialized-sr-register"></a>

#### BUG - Uninitialized SR Register
OpenTh does NOT initialize the SR register (cop0r12) of the new thread, and the
bootcode does not clear the TCB memory. So, when a TCB is used for the first time,
SR is whatever was in RAM: it can be a random value (seen on a SCPH-1001), or
zero, ie. Kernel Mode, IRQ's disabled, and COP2 disabled (seen on a SCPH-7001).
When closing/reopening threads, the SR register will have the value of the old
closed thread. So the new thread may get started with IRQs enabled. In worst
case, if the old thread should have switched to User Mode, it may even start
without access to KSEG0, KSEG1 memory.<br/>
To be safe, write the wanted value to [TCB+94h] after OpenTh, before
ChangeTh.<br/>

#### B(0Fh) - CloseTh(handle)
`int CloseTh(int handle);`<br/>
Marks the TCB for the specified thread as unused. The function can be used for
any threads, including for the current thread.<br/>
Closing the current thread doesn't terminate the current thread, so it may cause
problems once when opening a new thread. However, it should be stable to execute
the sequence "DisableInterrupts, CloseCurrentThread, ChangeOtherThread".<br/>
The return value is always 1 (even if the handle was already closed).<br/>

#### B(10h) - ChangeTh(handle)
`int ChangeTh(int handle);`<br/>
Pauses the current thread, and activates the selected new thread (or crashes if
the specified handle was unused or invalid).<br/>
The return value is always 1. It is stored in the R2 entry of the TCB of the old
thread, so it will be received once when changing back to the old thread.<br/>
Note: The BIOS doesn't automatically switch from one thread to another. So, all
other threads remain paused until the current thread uses ChangeTh to pass
control to another thread.<br/>
Each thread has its own CPU registers (R1..R31,HI,LO,SR,PC). The registers are
stored in the TCB of the old thread, and restored when switching back to that
thread. Mind that other registers (I/O Ports or GTE registers) aren't stored
automatically. When needed, they must be pushed/popped by software before/after
ChangeTh.<br/>

#### C(05h) - get\_free\_TCB\_slot()
`int get_free_TCB_slot(void);`<br/>
Subfunction for OpenTh, returns the number of the first free TCB (usually
in range 0..3) or FFFFFFFFh if there's no free TCB.<br/>

#### SYS(03h) ChangeThreadSubFunction(addr) ;syscall with r4=03h, r5=addr
Subfunction for ChangeTh. R5 contains the address of the new TCB. Just like all
exceptions, the syscall exception saves the CPU registers in the current TCB. It
then applies the new TCB as current TCB, and so enters the new thread when
returning from the exception.<br/>
