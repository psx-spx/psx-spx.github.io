#   Interrupt/Exception Handling
The Playstation's Kernel uses a very inefficient and unstable exception handler.
It may have been believed to be very powerful and flexible.<br/>

#### Inefficiency
The exception handler always saves and restores all CPU registers, including
such that aren't used in the exception handler. It then goes through a list of
installed interrupt handlers, and executes ALL of them. For example, a Timer0
IRQ is first passed to the Cdrom and Vblank handlers (which must reject it),
before it eventually reaches the Timer0 handler.<br/>

#### Unstable IRQ Handling
A fundamental mistake in the exception handler is that it doesn't memorize the
incoming IRQ flags. So the various interrupt handlers must check Port 1F801070h
one after another. A high priority handler may reject IRQ processing because the
desired IRQ flag wasn't set at that time. If the IRQ flag gets set in the
meantime, then a lower priority handler may process the IRQ. In worst case it
may even acknowledge it, so the high priority handler never receives it.<br/>
To avoid such problems, there should be only ONE handler installed for each IRQ
source. However, that isn't always possible because the Kernel automatically
installs some predefined handlers. Most noteworthy, the totally bugged
DefaultInterruptHandler is always installed, so it randomly triggers Events. It
can be removed with SysDeqIntRP(3,struc), where struc is the first element of the
priority 3 chain, and InitDefInt(3) adds it again. Fortunately, it does not
acknowledge the IRQs, unless SetIrqAutoAck was used to enable that fatal
behaviour.<br/>

#### B(18h) - ResetEntryInt()
`void ResetEntryInt(void);`<br/>
Applies the default "Exit" structure. It consists of a pointer to
ReturnFromException, the Kernel's exception stacktop minus 4 (the reason for the
minus 4 is unknown), and zeroes for the R16..R23,R28,R30 registers. Returns the
address of that structure.<br/>
See HookEntryInt for details.<br/>

#### B(19h) - HookEntryInt(addr)
`void HookEntryInt(struct JmpBuf *addr);`<br/>
addr points to a structure (with same format as for the setjmp function):<br/>
```
  00h 4    r31/ra,pc ;usually ptr to ReturnFromException function
  04h 4    r29/sp    ;usually exception stacktop, minus 4, for whatever reason
  08h 4    r30/fp    ;usually 0
  0Ch 4x8  r16..r23  ;usually 0
  2Ch 4    r28/gp    ;usually 0
```
The hook function is executed only if the ExceptionHandler has been fully
executed. After processing an IRQ, many interrupt handlers call
ReturnFromException to abort further exception handling, and thus skip the hook
function. Once the hook function has finished, it should execute
ReturnFromException.<br/>
The hook function is called with interrupts disabled, and with r2=1. That is
important if the hook address was recorded with setjmp, where it "returns" to the
setjmp caller, with r2 as "return value".<br/>

#### Priority Chains
The Kernel's exception handler has four priority chains, each may contain one
or more Interrupt or Exception handlers. The default handlers are:<br/>
```
  Prio Chain Content
  0    CdromDmaIrq, CdromIoIrq, SyscallException
  1    VblankIrq, Timer2Irq, Timer1Irq, Timer0Irq
  2    (empty)
  3    DefInt
```
CardSpecificIrq is in the priority 1 chain only while a memory card access runs.
PadCardIrq is put in the priority 2 chain by PAD_init2, StartPAD2 or StartCARD2,
and taken out by the matching stop function.<br/>
The exception handler calls all handlers, starting with the first element in the
priority 0 chain (ie. usually CdromDmaIrq). The separate handlers must check if
they want to process the IRQ. For example, CdromDmaIrq would process only CDROM
DMA IRQs, but not joypad IRQs or so.<br/>
If it has processed and acknowledged the IRQ, then the handler may execute
ReturnFromException, which causes the handlers of lower priority to be skipped.
If there are still other unacknowledged IRQs pending, then the hardware will
re-enter the exception handler as soon as the RFE opcode in ReturnFromException
re-enables interrupts.<br/>
EnterCriticalSection and ExitCriticalSection end in SyscallException, so they don't
reach the chains of lower priority, nor the hook function. For other exceptions, see
[SystemErrorUnresolvedException](misc-functions.md#misc-functions).<br/>

<a id="c02h-sysenqintrpprioritystruc-bugged-use-with-care"></a>

#### C(02h) - SysEnqIntRP(priority,struc)
`int SysEnqIntRP(int priority, struct HandlerInfo *struc);`<br/>
Inserts a new element in the specified priority chain. The new element is
inserted at the beginning of the chain, so (within that priority chain) the new
element has highest priority.<br/>
```
  00h 4  pointer to next element    (0=none)  ;this pointer is inserted by BIOS
  04h 4  pointer to SECOND function (0=none)  ;executed if func1 returns r2<>0
  08h 4  pointer to FIRST  function (0=none)  ;executed first
  0Ch 4  Not used (usually zero)
```
The SECOND function receives the return value of the FIRST function in r4. After
it has returned, the exception handler goes on with the next element. If there is no
FIRST function, then the SECOND function isn't called.<br/>
Do not add an element that is already in the same chain: the chain then becomes a
loop, and walking it never ends. The return value is 0.<br/>

<a id="c03h-sysdeqintrpprioritystruc-bugged-use-with-care"></a>

#### C(03h) - SysDeqIntRP(priority,struc)
`int SysDeqIntRP(int priority, struct HandlerInfo *struc);`<br/>
Removes the specified element from the specified priority chain, wherever it is in
the chain. Returns the element, or 0 if it was not in the chain (tested on
SCPH-1000, SCPH-1001, SCPH-5501 and SCPH-7001; the retail BIOS versions from 1.0
to 4.5 all have the same code for it). The code has two paths that would use an
uninitialized stack value, but they are never reached.<br/>
The FIRST function of an element may remove that same element. The exception
handler does then still go on with the element after it.<br/>

#### SYS(01h) - EnterCriticalSection()  ;syscall with r4=01h
Disables interrupts by clearing SR (cop0r12) Bit 2 and 10. Of these, Bit2 gets
copied to Bit0 once when returning from the syscall exception. Returns 1 if both
bits were set, returns 0 if one or both of the bits were already zero.<br/>

#### SYS(02h) - ExitCriticalSection()   ;syscall with r4=02h
Enables interrupts by setting SR (cop0r12) Bit 2 and 10. Of these, Bit2 gets
copied to Bit0 once when returning from the syscall exception. There's no return
value (all registers except SR and K0 are unchanged).<br/>

#### C(0Dh) - SetIrqAutoAck(irq,flag)
`void SetIrqAutoAck(uint32_t irq, int flag);`<br/>
Specifies if the DefaultInterruptHandler shall automatically acknowledge IRQs.
The "irq" parameter is the number of the interrupt, ie. 00h..0Ah = IRQ0..IRQ10.
The "flag" value should be 0 to disable AutoAck, or non-zero to enable AutoAck.
By default, AutoAck is disabled for all IRQs.<br/>
Mind that the DefaultInterruptHandler is totally bugged. Especially the AutoAck
feature doesn't work very well: It may cause higher priority handlers to miss
their IRQ, and it may even cause the DefaultInterruptHandler to miss its own
IRQs.<br/>

#### C(06h) - ExceptionHandler()
`void ExceptionHandler(void);`<br/>
The C(06h) vector points to the exception handler, ie. to the function that is
invoked from the 4 opcodes at address 80000080h. Those opcodes jump directly to
the exception handler, so patching the C(06h) vector has no effect.<br/>
Reading the C(06h) entry can be used to let a custom 80000080h handler pass
control back to the default handler. That is done by a "direct" jump, not by the
usual "MOV R9,06h / CALL 0C0h" method, which would destroy main program's R9
register.<br/>
Also, reading C(06h) may be useful for patching the exception handler. The
handler contains a bunch of NOP opcodes, which seem to be intended to insert
additional opcodes, such as debugger exception handling. Note: InitCARD2 replaces
the first three of those NOPs (at 00000CF0h, or 00000CC0h in BIOS v1.0 to v2.0) by
a call to the Memory Card IRQ handling.<br/>
BUG: BIOS versions 1.0 to 2.0 tried to examine a copy of cop0r13 in r2 register,
but forgot to copy cop0r13 to r2, so they examined garbage (the r2 value of the
main program). The check is needed for IRQs that occur on a GTE command: the
handler must skip that opcode, because the GTE has already executed it. This was
fixed in BIOS v2.1. Additionally, most commercial games still include patches
for compatibility with the old BIOS.<br/>

#### B(17h) - ReturnFromException()
`void ReturnFromException(void);`<br/>
Restores the CPU registers (R1-R31,HI,LO,SR,PC), except R26/K0, from the current
TCB. This function is usually executed automatically at the end of the
ExceptionHandler. However, functions in the exception chain may call
ReturnFromException to return immediately, without processing chain elements of
lower priority.<br/>

#### C(00h) - EnqueueTimerAndVblankIrqs(priority) ;used with prio=1
`int EnqueueTimerAndVblankIrqs(int priority);`<br/>
#### C(01h) - EnqueueSyscallHandler(priority) ;used with prio=0
`int EnqueueSyscallHandler(int priority);`<br/>
#### C(0Ch) - InitDefInt(priority) ;used with prio=3
`int InitDefInt(int priority);`<br/>
Internally used to add some default IRQ and Exception handlers.<br/>
EnqueueTimerAndVblankIrqs also disables IRQ0 and IRQ4..IRQ6 in I\_MASK, and resets
the timers (mode and target are set to 0, and the ChangeClearRCnt flag to 1; tested
for timer 1).<br/>
InitDefInt also disables AutoAck (see SetIrqAutoAck; tested for IRQ1). It returns 0.<br/>

#### No Nested Exceptions
The Kernel doesn't support nested exceptions. That would require a decreasing
exception stack. However, the kernel saves the incoming CPU registers in the
current TCB, and uses an exception stack with fixed start address for internal
push/pop during exception handling. So, nesting would overwrite these values.
Do not enable IRQs, and don't trap other exceptions (like break or syscall
opcodes, or memory or overflow errors) during exception handling.<br/>
Note: The exception stack has a fixed size of 1000h bytes. It is at
000075D8h..000085D7h (BIOS v2.1 and up), or 000075C8h..000085C7h (v1.0 to v2.0).
If it overflows, it overwrites other kernel variables, first the pointer that was
set by HookEntryInt (taken from the BIOS code, not tested).<br/>
