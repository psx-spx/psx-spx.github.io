#   Memory Card Read/Write Commands
#### Reading Data from Memory Card
```
  Send Reply Comment
  81h  N/A   Memory card address
  52h  FLAG  Send Read Command (ASCII "R"), Receive FLAG Byte
  00h  5Ah   Receive Memory Card ID1
  00h  5Dh   Receive Memory Card ID2
  MSB  (00h) Send Address MSB  ;\sector number (0..3FFh)
  LSB  (pre) Send Address LSB  ;/
  00h  5Ch   Receive Command Acknowledge 1  ;<-- late /ACK after this byte-pair
  00h  5Dh   Receive Command Acknowledge 2
  00h  MSB   Receive Confirmed Address MSB
  00h  LSB   Receive Confirmed Address LSB
  00h  ...   Receive Data Sector (128 bytes)
  00h  CHK   Receive Checksum (MSB xor LSB xor Data bytes)
  00h  47h   Receive Memory End Byte (should be always 47h="G"=Good for Read)
```
Non-sony cards additionally send eight 5Ch bytes after the end flag, and
acknowledge the end flag and the first seven of the 5Ch bytes (tested on three
64 KByte cards). After a write command, one of these cards sends only seven, and
acknowledges the first six (the other two were not tested).<br/>
When sending an invalid sector number, original Sony memory cards respond with
FFFFh as Confirmed Address. They then abort the transfer without sending any
data, checksum, or end flag. The PocketStation does the same. Some third-party
memory cards respond with the sector number ANDed with 3FFh, and transfer the
data for that adjusted sector number (all three tested 64 KByte cards do so). The BIOS card
functions report an error for sector 400h even on such cards.<br/>

#### Writing Data to Memory Card
```
  Send Reply Comment
  81h  N/A   Memory card address
  57h  FLAG  Send Write Command (ASCII "W"), Receive FLAG Byte
  00h  5Ah   Receive Memory Card ID1
  00h  5Dh   Receive Memory Card ID2
  MSB  (00h) Send Address MSB  ;\sector number (0..3FFh)
  LSB  (pre) Send Address LSB  ;/
  ...  (pre) Send Data Sector (128 bytes)
  CHK  (pre) Send Checksum (MSB xor LSB xor Data bytes)
  00h  5Ch   Receive Command Acknowledge 1
  00h  5Dh   Receive Command Acknowledge 2
  00h  4xh   Receive Memory End Byte (47h=Good, 4Eh=BadChecksum, FFh=BadSector)
```
Not all cards send the end bytes 4Eh and FFh. The following was seen on one
third-party 64 KByte card, other cards may differ. Upon a wrong checksum, it
doesn't acknowledge the checksum byte, and doesn't send an end byte, but it stores
the data anyway. It ANDs the sector number with 3FFh, and computes the
checksum with the adjusted number. So a write to an invalid sector number fails
(unless the checksum is made for the adjusted number), but does still overwrite the
adjusted sector. If the transfer is stopped after sending the sector number, then
the sector is left erased (first byte 80h, all others FFh).<br/>

#### Get Memory Card ID Command
```
  Send Reply Comment
  81h  N/A   Memory card address
  53h  FLAG  Send Get ID Command (ASCII "S"), Receive FLAG Byte
  00h  5Ah   Receive Memory Card ID1
  00h  5Dh   Receive Memory Card ID2
  00h  5Ch   Receive Command Acknowledge 1
  00h  5Dh   Receive Command Acknowledge 2
  00h  04h   Receive 04h
  00h  00h   Receive 00h
  00h  00h   Receive 00h
  00h  80h   Receive 80h
```
This command is supported by original Sony memory cards, and by the PocketStation
(which returns the above values). Three tested third-party cards treat it as
invalid command. It is not certain
if all sony cards respond with the same values, and what meaning they have.
They might be number of sectors (0400h) and sector size (0080h), or something
else.<br/>

#### Invalid Commands
```
  Send Reply Comment
  81h  N/A   Memory card address
  xxh  FLAG  Send Invalid Command (anything other than "R", "W", or "S")
```
Transfer aborts immediately after the faulty command byte, or, occasionally
after one more byte (with response FFh to that extra byte). The former is what
three third-party cards do: they send the FLAG byte without acknowledging
it.<br/>

#### FLAG Byte
The initial value of the FLAG byte on power-up (and when re-inserting the
memory card) is 08h.<br/>
Bit3=1 indicates that the directory wasn't read yet, which allows sensing
memory card changes. Bit3 is NOT reset when reading from the card, but rather
when writing to it. To reset the flag, games usually issue a dummy write to
sector number 003Fh. This more or less unnecessarily stresses the lifetime of
that sector. On one third-party card, sending only the first two bytes of the
write command (81h,57h) and then deselecting the card is enough. Sector 003Fh was
unchanged after that, other sectors were not checked.<br/>
Bit2=1 seems to be intended to indicate write errors. However, the write
command always seems to finish without setting that bit. Instead, the error
flag may get set on the NEXT command. One third-party card didn't set it on the
next commands after a write with wrong checksum, with invalid sector number, or
stopped after the sector number.<br/>
Note: Some (not all) non-sony cards also have Bit5 of the FLAG byte set.<br/>

#### Timings
IRQ7 is usually triggered circa 1500 cycles after sending a byte (counted from
the beginning of the first bit). It is circa 1530..1720 cycles on three third-party
cards, and circa 1490..2040 cycles on a PocketStation. There are two exceptions. The
last byte doesn't trigger IRQ7 (on the third-party cards, that is the last 5Ch byte
after the end flag). After the 7th byte of the Read command, an additional
delay of circa 31000 cycles occurs before IRQ7 gets triggered. That extra delay
occurs only on original Sony cards and on the PocketStation (where IRQ7 comes circa
29350 cycles after sending the byte), not on cards from other manufacturers.<br/>
There seem to be no extra delays in the Write command. It seems that the data
is written on the fly, and that one doesn't need to do any write-busy handling.
This is not certain: theoretically, the write shouldn't start until verifying
the checksum, so it couldn't be done on the fly at all. However, one third-party
card does start before that: it erases the sector once it has received the sector
number, and stores the data even if the checksum is wrong.<br/>

#### Notes
Responses in brackets are don't care. (00h) means usually zero. (pre) means
usually equal to the previous command byte (eg. the response to LSB is
MSB).<br/>

Memory cards are reportedly "Flash RAM", but this sounds wrong. They might be
battery backed SRAM, or FRAM, or slower EEPROM or FLASH ROM, or vary from card
to card.<br/>
