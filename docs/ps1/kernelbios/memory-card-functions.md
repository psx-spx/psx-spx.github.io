#   Memory Card Functions
#### General File Functions
Memory Cards aka Backup Units (bu) are basically accessed via normal file
functions, with device names "bu00:" (Slot 1) and "bu10:" (Slot 2),<br/>
[File Functions](file-functions.md#file-functions)<br/>
Before using the file functions for memory cards, first call
InitCARD2(pad\_enable), then StartCARD2(), and then \_bu\_init().<br/>

#### File Header, Filesize, and Sector Alignment
The first 100h..200h bytes (2..4 sectors) of the file must contain the title
and icon bitmap(s). For details, see:<br/>
[Memory Card Data Format](../sio/controllersandmemorycards/memory-card-data-format.md#memory-card-data-format)<br/>
The filesize must be a multiple of 2000h bytes (one block). The maximum size
would be 1E000h bytes (when using all 15 blocks on the memory card). The
filesize must be specified when creating the file (ie. accessmode bit9=1, and
bit16-31=number of blocks). Once the file is created, the BIOS does NOT allow to
change the filesize (unless by deleting and re-creating the file).<br/>
When reading/writing files, the amount of data must be a multiple of 80h bytes
(one sector), and the file position must be aligned to an 80h-byte boundary,
too. There's no restriction on fragmented files, ie. one may cross 2000h-byte
block boundaries within the file.<br/>

#### Poor Memcard Performance
PSX memory card accesses are typically very slow. That is not so much because of
the hardware, but rather because of inefficient code at the BIOS side. The
original BIOS tries to synchronize memory card accesses with joypad accesses
simply by accessing only one sector per frame, although it could access circa
two sectors.
To make matters worse, the BIOS accesses Slot 1 only on each second frame, and
Slot 2 only on each other frame. In 99% of all cases only one slot is accessed
at once, so the access rate drops to 0.5 sectors per frame.<br/>
Moreover, the memory card id, directory, and broken sector list occupy 36
sectors, although the whole information would fit into 4 or 5 sectors. A
workaround would be to read only the first few bytes, and to skip the additional
unused bytes. That would also mean to skip the checksums, which are
unfortunately stored at the end of the sector.<br/>
And, anytime when opening a file (in synchronous mode), the BIOS additionally
reads sector 0 (that is where it notices if the card was changed). This gets
especially slow when opening a bunch of files, eg. when extracting the title/icon
from all available files on the card. The same applies to firstfile2, rename,
erase, and undelete, but not to nextfile, and not to opening an existing file in
asynchronous mode.<br/>

#### Asynchronous Access
The BIOS supports synchronous and asynchronous memory card access.<br/>
Synchronous means that the BIOS function doesn't return until the access has
completed. Due to the poor performance, the function then spends about 75% of
the time on inactivity (except in nocash PSX bios, which has better
performance).<br/>
Asynchronous means that the BIOS function returns immediately after invoking the
access. The access then continues on interrupt level, and returns an event when
finished.<br/>
The file "read" and "write" functions act asynchronously when accessmode bit15
is set when opening the file. Additionally, the A(ACh) \_card\_load(port)
function can be used to tell the BIOS to load the directory entries and broken
sector list to its internal RAM buffers. For example, a game can do this during
its title screen, so the BIOS doesn't need to load that data when the game
enters its memory card menu.<br/>
All other functions like erase or format always act synchronously. Opening an
existing file with accessmode bit15 set, and nextfile, complete immediately
without accessing the card at all (so open works only if the directory is already
loaded, otherwise it fails with error code 02h, or 1Ch when creating a file).
firstfile2 reads sector 0. If the directory wasn't yet
read, or if the card was changed, then open and firstfile2 load the directory in
synchronous fashion.<br/>
Unfortunately, the asynchronous response doesn't rely on a single callback
event, but rather on a bunch of different events which must be all allocated and
tested by the game. One of these events is delivered on completion. Which one
depends on whether the function completed okay, or if an error occurred.<br/>

#### Multitap Support (and Multitap Problems)
The BIOS has some partial support for accessing more than two memory cards (via
Multitap adaptors). Device/port names "bu01:", "bu02:", "bu03:" allow to access
extra memory cards in slot1, and "bu11:", "bu12:", "bu13:" in slot2. Namely,
those names will send values 82h, 83h, 84h to the memory card slot (instead of
the normal 81h value).<br/>
However, the BIOS directory\_buffer and broken\_sector\_list do support only two
memory cards (one in slot1 and one in slot2). So, trying to access more memory
cards may cause great data corruption (though there might be a way to get the
BIOS to reload those buffers before accessing a different memory card).<br/>
Aside from that problem, the BIOS functions are very slow even when accessing
only two memory cards. Trying to use the BIOS to access up to eight memory cards
would be even slower, which would be more annoying than useful.<br/>

#### B(4Ah) - InitCARD2(pad\_enable)  ;uses/destroys k0/k1 !!!
`int InitCARD2(int pad_enable);`<br/>
#### B(4Bh) - StartCARD2()
`int StartCARD2(void);`<br/>
#### B(4Ch) - StopCARD2()
`int StopCARD2(void);`<br/>
#### A(55h) or A(70h) - \_bu\_init()
`int _bu_init(void);`<br/>
\_bu\_init also writes a copy of sector 0 to sector 3Fh of the memory card.<br/>

```
  --- Below are some lower level memory card functions ---
```

#### A(ABh) - \_card\_info(port)
`int _card_info(int port);`<br/>
#### B(4Dh) - \_card\_info\_subfunc(port)  ;subfunction for "\_card\_info"
`int _card_info_subfunc(int port);`<br/>
Can be used to check if the most recent call to \_card\_write has completed
okay. Issues an incomplete dummy read command (similar to B(4Fh) -
\_card\_read). The read command is aborted when receiving the status
byte from the memory card (the actual data transfer is skipped).<br/>
The functions return 1=okay, or 0=failed (if the previous command for that slot is
still busy). Completion is delivered as event (class=F0000011h), and, only for
\_card\_info, also as event (class=F4000001h).<br/>
BUG: When \_card\_info fails because the slot is busy, it still disturbs the
operation in progress: The class=F4000001h event of a previous \_card\_info is not
delivered, and an asynchronous file read stops after the current sector, without
delivering its class=F4000001h event.<br/>

#### A(AFh) - card\_write\_test(port)  ;not supported by old CEX-1000 version
`int card_write_test(int port);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument, int return (0 or 1).<br/>
Resets the card changed flag. This flag isn't automatically reset after reading
the flag. Instead, it is reset upon sector writes. To do that, this function
issues a dummy write to sector 3Fh (with whatever data is in the BIOS sector
buffer). The function returns without waiting for completion, which is delivered as
events (class=F0000011h and class=F4000001h).<br/>

#### B(50h) - \_new\_card()
`void _new_card(void);`<br/>
Normally any memory card read/write functions fail if the BIOS senses the card
change flag to be set. Calling this function tells the BIOS to ignore the card
change flag on the next read/write operation. The function is internally used
when loading the "MC" ID from sector 0, and when calling the card\_write\_test
function to acknowledge the card change flag.<br/>

#### B(4Eh) - \_card\_write(port,sector,src)
`int _card_write(int port, int sector, const uint8_t *src);`<br/>
#### B(4Fh) - \_card\_read(port,sector,dst)
`int _card_read(int port, int sector, uint8_t *dst);`<br/>
Invokes asynchronous reading/writing of a single sector. The function returns
1=okay, or 0=failed (on invalid sector numbers, or if the previous command for
that slot is still busy). The actual I/O is done on IRQ
level. Completion of the I/O command transmission can be checked, among others,
via get/wait\_card\_status(slot) functions (with slot=port/10h).<br/>
Completion is also delivered as event (class=F0000011h). Caution: The BIOS
undelivers these events on each Vblank after StartCARD2 (except spec=8001h). So
TestEvent works only if it is called before the next Vblank, otherwise the event
is lost.<br/>
In case of the write function, completion of the transmission does NOT mean that
the actual writing has completed. Instead, write errors are indicated upon
completion of the write transmission for the next sector (event F0000011h with
spec=8001h, the card status is 01h=ready in that case). \_card\_read does not
report such errors. If there are no further sectors to be written, one can use
\_card\_info to verify completion of the last written sector (taken from the BIOS
code, not tested).<br/>
The sector number should be in range of 0..3FFh. The function also accepts
sector 400h, which is probably a BUG. The specified sector number is directly
accessed (it is NOT parsed through the broken sector replacement list).<br/>

#### B(5Ch) - \_card\_status(slot)
`uint8_t _card_status(int slot);`<br/>
#### B(5Dh) - \_card\_wait(slot)
`uint8_t _card_wait(int slot);`<br/>
Returns the status of the most recent I/O command, possible values are:<br/>
```
  01h=ready
  02h=busy/read
  04h=busy/write
  08h=busy/info
  11h=failed/timeout (eg. when no cartridge inserted)
  21h=failed/general error
```
\_card\_status returns immediately, \_card\_wait waits until a non-busy
state occurs.<br/>

#### A(A7h) - bufs\_cb\_0()
`void bufs_cb_0(void);`<br/>
#### A(A8h) - bufs\_cb\_1()
`void bufs_cb_1(void);`<br/>
#### A(A9h) - bufs\_cb\_2()
`void bufs_cb_2(void);`<br/>
#### A(AAh) - bufs\_cb\_3()
`void bufs_cb_3(void);`<br/>
#### A(AEh) - bufs\_cb\_4()
`void bufs_cb_4(void);`<br/>
These five callback functions are internally used by the BIOS, notifying other
BIOS functions about (un-)successful completion of memory card I/O commands.<br/>

#### B(58h) - \_card\_chan()
`int _card_chan(void);`<br/>
This is a subfunction for the five bufs\_cb_\_xxx functions. Returns the port
number of the most recently completed command (eg. 00h=slot1, 10h=slot2).<br/>

#### A(ACh) - \_card\_load(port)
`int _card_load(int port);`<br/>
Invokes asynchronous reading of the memory card directory. The function isn't
too useful. The BIOS tends to read the directory automatically in various places
in synchronous mode, so there isn't much chance to replace that by asynchronous
reading. Returns 1=okay, completion is delivered as event
(class=F4000001h).<br/>

#### A(ADh) - \_card\_auto(flag)
`int _card_auto(int flag);`<br/>
Can be used to enable/disable auto format (0=off, 1=on). The \_bu\_init function
initializes auto format as disabled. If auto format is enabled, then the BIOS
automatically formats memory cards if it has failed to read the "MC" ID bytes on
sector 0. That applies to synchronous functions (like open and firstfile2), but
not to \_card\_load. Returns the old flag.<br/>
Although potentially useful, activating this feature is rather destructive. For
example, read errors on sector 0 might occur accidentally due to improperly
inserted cards with dirty contacts. So it would be better to prompt the user
whether or not to format the card, rather than doing that automatically.<br/>

#### C(1Ah) - set\_card\_find\_mode(mode)
`void set_card_find_mode(int mode);`<br/>
#### C(1Dh) - get\_card\_find\_mode()
`int get_card_find_mode(void);`<br/>
Allows to get/set the card find mode (0=normal, 1=find deleted files). The mode
setting affects only the firstfile2/nextfile functions. All other file functions
use fixed mode settings (always mode=0 for open, rename, erase, and mode=1 for
undelete).<br/>
Deleted files are no longer found after the directory was reloaded via
\_card\_load.<br/>
Caution: Using open, rename, erase, or undelete on a memory card resets the card
find mode to 0. An open that fails because there is no card inserted leaves it
unchanged.<br/>
