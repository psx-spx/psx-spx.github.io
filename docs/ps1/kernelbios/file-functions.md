#   File Functions
#### A(00h) or B(32h) - open(filename, accessmode) - Opens a file for IO
`int open(const char *filename, int accessmode);`<br/>
```
  out: V0  File handle (00h..0Fh), or -1 if error.
```
Opens a file on the target device for io. Accessmode is set like this:<br/>
```
  bit0     1=Read  ;\These bits aren't actually used by the BIOS, however, at
  bit1     1=Write ;/least 1 should be set; won't work when all 32bits are zero
  bit2     1=Exit without waiting for incoming data (when TTY buffer empty)
  bit9     0=Open Existing File, 1=Create New file (memory card only)
  bit12    1=Call the device's ioctl on each read and _cdevscan (see C(16h))
  bit15    1=Asynchronous mode (memory card only; don't wait for completion)
  bit16-31 Number of memory card blocks for a new file on the memory card
```
The PSX can have a maximum of 16 files open at any time. 2 handles are always
reserved for std\_io, so only 14 handles are available for actual files. Some
functions (cd, testdevice, erase, undelete, format, firstfile2, rename)
temporarily allocate 1 filehandle. rename tries to use 2 filehandles, but it
accidentally uses only 1 handle, too. So, for example, erase would fail if more
than 13 file handles are opened by the game.<br/>
Caution: If there is no free handle, then the functions do not return an error
to the caller. Instead, they call \_ioabort, which jumps to the address in
the ioabortbuffer.<br/>
For cdrom, ";1" is appended if the filename has no version suffix. Paths of up to
56 characters (not counting the device name) do work.<br/>
When creating a memory card file, the filename is cut to 20 characters (opening
the file with the longer name fails). With number of blocks=0, the file occupies
one block, but has filesize 0.<br/>
BUG: When creating a file with two or more blocks, the size and filename in the
directory entries of the further blocks aren't cleared. If those blocks belonged to
deleted files, then they keep the old values.<br/>

#### A(01h) or B(33h) - lseek(fd, offset, seektype) - Move the file pointer
`int lseek(int fd, int offset, int seektype);`<br/>
```
   seektype 0 = from start of file        (with positive offset)
            1 = from current file pointer (with positive/negative offset)
            2 = No effect (should be from end of file)
  out: V0  New file position, or -1 if failed (bad fd, or seektype>2)
```
Moves the file pointer the number of bytes in A1, relative to the location
specified by A2. For seektype 2, the BIOS ignores the offset, and returns the
unchanged file position without error. Movement beyond the end of the file is
not checked.<br/>

#### A(02h) or B(34h) - read(fd, dst, length) - Read data from an open file
`int read(int fd, void *dst, int length);`<br/>
```
  out: V0  Number of bytes actually read, negative if failed.
```
Reads the number of bytes from the specified open file. The file position and
length must be multiples of 80h for memory card (bu:), and multiples of 800h for
cdrom (cdrom:).<br/>
For cdrom: Returns -1 if failed. At the end of the file, the return value is
clipped to the filesize, but the buffer still receives whole 800h-byte sectors.
With length=0, the function calls SystemError("D",0Ch), which hangs. It returns
-1 (with error code 10h) only if the program has replaced A(A1h).<br/>
For memory cards: Returns -1=failed, -2=timeout (eg. no card inserted), or
-3=card was changed. The error code in \_get\_errno() is 16h for a wrong file
position, 10h if another access is still in progress, or 0 if the error occurred
during the transfer. If
length isn't a multiple of 80h, then only the whole sectors are read, and the
return value is 0 (or an old error value, if an earlier access has failed). In
asynchronous mode, the return value is 0 (or -1 if the request was
rejected).<br/>
BUG: If an asynchronous read is rejected because a \_card\_read is still in
progress on the same slot, then it is started nevertheless when \_card\_read
completes. It skips the first sector (that part of the buffer is left unchanged),
and delivers the event for "done okay".<br/>
BUG: The memory card functions check only the start position against the
filesize. If read or write crosses the end of the file, then no error is
returned, and the return value of synchronous transfers is the full length. In
synchronous mode, the first sector after the end is sector 24h (the first unused
entry of the broken sector replacement area), and the next ones are sector
0,1,2,etc., so writing more than 80h bytes past the end of the file overwrites
the card ID and the directory, and in asynchronous mode, all sectors after the
end are accessed at sector 24h.<br/>
BUG: After reading N sectors from memory card in asynchronous mode, the file
position is increased by only N-1 sectors, so the next read returns the last
sector again. Use lseek before the next read. Asynchronous writes aren't
affected.<br/>

#### A(03h) or B(35h) - write(fd, src, length) - Write data to an open file
`int write(int fd, const void *src, int length);`<br/>
```
  out: V0  Number of bytes written.
```
Writes the number of bytes to the specified open file. For memory cards, the
same rules and return values as for "read" apply. Writing to the cdrom returns
0.<br/>

#### A(04h) or B(36h) - close(fd) - Close an open file
`int close(int fd);`<br/>
Returns r2=fd (or r2=-1 if failed).<br/>
For memory card files with an asynchronous transfer in progress, it returns -1
(error code 10h). Trying to close the file again after the transfer fails,
too.<br/>

#### A(08h) or B(3Ah) - getc(fd) - read one byte from file
`int getc(int fd);`<br/>
```
  out: R2=character (sign-expanded) or FFFFFFFFh=error
```
Internally redirects to "read(fd,tempbuf,1)". The returned character is
sign-expanded, so a return value of FFFFFFFFh could mean either character FFh,
or error. This works only for TTY: cdrom and memory cards cannot read single
bytes, so for them the function always returns FFFFFFFFh.<br/>

#### A(09h) or B(3Bh) - putc(char,fd) - write one byte to file
`int putc(int c, int fd);`<br/>
Observe that "fd" is the 2nd parameter (not the 1st parameter as usual).<br/>
```
  out:  R2=Number of bytes actually written, -1 if failed
```
Internally redirects to "write(fd,tempbuf,1)". For memory cards, nothing is
written, and the return value is 0.<br/>

#### B(40h) - cd(name) - Change the current directory on target device
`int cd(const char *name);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument, int return.<br/>
Changes the current directory on the specified device, which should be "cdrom:"
(memory cards don't support directories). The PSX supports only a current
directory, but NOT a current device. After cd, the directory name may be omitted
from filenames, but the device name must be still included in all
filenames.<br/>
```
  in:  A0  Pointer to new directory path (eg. "cdrom:\path")
```
BUG: For cdrom, the return value is accidentally reversed: 0=okay, or 1=failed
to load the path table (without changing the error code). With an empty drive,
the function calls SystemError("D",0Ch), so it returns 1 only if the program has
replaced A(A1h). For unknown devices, it is 0, too (with error code 13h in
\_get\_errno), and so it is for memory cards (taken from the BIOS code, not
tested).<br/>
The function doesn't verify if the directory exists. It returns 0 for missing
directories, and also for paths with a trailing backslash (eg. "cdrom:\path\").
In both cases, files without path aren't found thereafter.<br/>
Caution: For cdrom, the function always loads the path table from the disk, even
if it was already stored in RAM. So cd causes useless slow read/seek
delays.<br/>

#### B(42h) - firstfile2(filename,direntry) - Find first file to match the name
`struct DirEntry *firstfile2(const char *filename, struct DirEntry *direntry);`<br/>
Returns r2=direntry (or r2=0 if no matching files).<br/>
Searches for the first file to match the specified filename. The filename may
contain "?" and "\*" wildcards. "\*" means to ignore ALL following characters.
Accordingly, one cannot specify any further characters after the "\*" (eg.
"DATA\*" would work, but "\*.DAT" matches all files). "?" is meant to ignore a
single character cell.<br/>
An empty filename (eg. "cdrom:") is treated as "\*".<br/>
BUG: "\*" is replaced by as many "?" as are needed to extend the whole string
(without device name, but including the path) to 20 characters. So
"cdrom:\DATABASE\\\*" finds only names of up to 10 characters (including the
";1"). A string with enough "?" characters instead of "\*" doesn't have that
limit.<br/>
For cdrom, the version suffix isn't added automatically (unlike as for open), so
"FILE.EXT" doesn't find "FILE.EXT;1". The first entry in "\*" listings is the
parent directory (with filename 01h), the entry for the current directory (00h) is
never returned.<br/>
Note: The "?" wildcards (but not "\*") can be used also in all other file
functions, causing the function to use the first matching name. For example,
erase "????" would erase the first matching file, not all matching files. For
cdrom, open accepts "?" only in the filename, not in directory names.<br/>
Start the name with the device you want to address (ie. pcdrv:). It is not
certain if different drives can be accessed as normal by their drive names (a:,
c:). If path is omitted after the device, the current directory will be
used.<br/>
A direntry structure looks like this:<br/>
```
  00h 14h Filename, terminated with 00h
  14h 4   File attribute (always 0 for cdrom) (50h=norm or A0h=del for card)
  18h 4   File size
  1Ch 4   Not used (not written by the cdrom and memory card functions)
  20h 4   First Sector Number
  24h 4   Not used (not written by the cdrom and memory card functions)
```
BUG: For memory card files with 20-character names, the ending 00h byte of the
name overwrites the attribute, so it is 0 instead of 50h.<br/>
BUG: If "?" matches the ending 00h byte of a name, then any further characters
in the search expression are ignored (eg. "FILE?.DAT" would match to
"FILE2.DAT", but accidentally also to "FILE").<br/>
BUG: For CDROM, the BIOS includes some code that is intended to detect disk
changes during firstfile2/nextfile operations. If the disk was changed, then
nextfile loads the new path table and returns 0, but it accidentally restores the
ID value of the old disk. So file handles that were opened on the old disk are
still accepted, and read data from the new disk. (Without nextfile, using such
handles returns error 10h.) The ID value is made from the volume size and the
path table, so disks with same values cannot be distinguished anyways (taken from
the BIOS code, not tested).<br/>
BUG: firstfile2/nextfile internally uses an FCB. On the first call to
firstfile2, the BIOS searches for a free FCB, and uses it as "search fcb". It
doesn't mark that FCB as allocated, so other file functions may accidentally use
the same FCB. Moreover, the BIOS memorizes that "search fcb". Even when starting
a new search via another call to firstfile2, it keeps using that FCB for search,
without checking if the FCB is still free. A possible workaround is not to have
any files opened during firstfile2/nextfile operations.<br/>

#### B(43h) - nextfile(direntry) - Searches for the next file to match the name
`struct DirEntry *nextfile(struct DirEntry *direntry);`<br/>
Returns r2=direntry (or r2=0 if no more matching files).<br/>
Uses the settings of a previous firstfile2/nextfile command.<br/>
Caution: Opening a file changes the position of the search. For cdrom, nextfile
does then continue after the opened file. For memory cards, files before the opened
one are skipped, too. A failed open, read, and CdReadSector don't affect
cdrom searches. After cd, nextfile returns 0.<br/>

#### B(44h) - rename(old\_filename, new\_filename)
`int rename(const char *old_filename, const char *new_filename);`<br/>
Returns 1=okay, or 0=failed.<br/>
If the new name is shorter, then the rest of the old name remains in the directory
entry, after the ending 00h byte.<br/>
BUG: The new name isn't cut to 20 characters. 22 characters are written to the
directory entry, and any further ones overwrite the next directory entry in RAM, so
the file in the next block isn't found until the directory is reloaded.<br/>

#### B(45h) - erase(filename) - Delete a file on target device
`int erase(const char *filename);`<br/>
Returns 1=okay, or 0=failed.<br/>
Only the allocation states in the directory are changed (from 51h..53h to
A1h..A3h), the filename and filesize are kept.<br/>

#### B(46h) - undelete(filename)
`int undelete(const char *filename);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument, int return.<br/>
Returns 1=okay, or 0=failed.<br/>
Restores a deleted memory card file with all of its blocks. The error code is 02h
if there is no such deleted file (or if its first block is used by another file
meanwhile), or 11h if a file with that name exists.<br/>

#### B(41h) - format(devicename)
`int format(const char *devicename);`<br/>
Erases all files on the device (ie. for formatting memory cards).<br/>
Returns 1=okay, or 0=failed.<br/>
BUG: The function doesn't check if writing to the memory card has worked. It
returns 1 even if there is no card inserted.<br/>
Note: For cdrom, the functions rename, erase, undelete, and format do nothing,
and return 1.<br/>

#### B(54h) - \_get\_errno()
`int _get_errno(void);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): takes no argument and returns the error word.<br/>
Indicates the reason for the most recent file function error (open,
lseek, read, write, close, _get_error, ioctl, cd,
testdevice, erase, undelete, format, rename). Use
_get_errno() ONLY if an error has occurred (the error code isn't reset to zero
by functions that are passing okay). firstfile2/nextfile do NOT affect
_get_errno() (except firstfile2 with an unknown device name, error 13h). See
below list of File Error Numbers for more info.<br/>

#### B(55h) - \_get\_error(fd)
`int _get_error(/* ? */ int fd);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument (passed straight to the handle lookup), int return.<br/>
Basically the same as B(54h), but allows to specify the file handle for which
error information is to be received. Accordingly, it doesn't work for functions
that use 'hidden' internal file handles (eg. erase, or unsuccessful open).
Returns FCB[18h], or FFFFFFFFh if the handle is invalid/unused.<br/>

#### A(05h) or B(37h) - ioctl(fd,cmd,arg)
`int ioctl(int fd, int cmd, int arg);`<br/>
Used only for TTY.<br/>

#### A(07h) or B(39h) - isatty(fd)
`int isatty(int fd);`<br/>
Returns bit1 of the file's DCB flags. That bit is set only for Duart/TTY, and
is cleared for Dummy/TTY, Memory Card, and CDROM.<br/>

#### B(59h) - testdevice(devicename)
`int testdevice(const char *devicename);`<br/>
Prototype read from the retail BIOS (SCPH-7001 v4.1): one argument, int return.<br/>
Checks the devicename, and if it's accepted, calls a device specific function.
For the existing devices (cdrom,bu,tty) that specific function simply returns
without doing anything. Maybe other devices (like printers or modems) would do
something more useful.<br/>
Returns 1=okay (cdrom,tty), or 0=failed (unknown device). For memory cards it
accidentally returns 0, too (because the function for bu doesn't set a return
value).<br/>

#### File Error Numbers for B(54h) and B(55h)
```
  00h okay (though many successful functions leave old error code unchanged)
  02h file not found
  06h bad device port number (tty2 and up)
  09h invalid or unused file handle
  10h general error (physical I/O error, unformatted, disk changed for old fcb)
  11h file already exists error (create/undelete/rename)
  12h tried to rename a file from one device to another device
  13h unknown device name
  16h sector alignment error, or fpos>=filesize, unknown seektype or ioctl cmd
  18h not enough free file handles
  1Ch not enough free memory card blocks
  FFFFFFFFh invalid or unused file handle passed to B(55h) function
```
