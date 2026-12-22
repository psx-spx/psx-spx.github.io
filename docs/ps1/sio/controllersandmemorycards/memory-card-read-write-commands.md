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
Non-sony cards additionally send eight 5Ch bytes after the end flag.<br/>
When sending an invalid sector number, original Sony memory cards respond with
FFFFh as Confirmed Address. They then abort the transfer without sending any
data, checksum, or end flag. Some third-party memory cards respond with the
sector number ANDed with 3FFh, and transfer the data for that adjusted sector
number. Others also refuse it (the BIOS card functions report an error).<br/>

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
This command is supported only by original Sony memory cards. It is not certain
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
after one more byte (with response FFh to that extra byte).<br/>

#### FLAG Byte
The initial value of the FLAG byte on power-up (and when re-inserting the
memory card) is 08h.<br/>
Bit3=1 indicates that the directory wasn't read yet, which allows sensing
memory card changes. Bit3 is NOT reset when reading from the card, but rather
when writing to it. To reset the flag, games usually issue a dummy write to
sector number 003Fh. This more or less unnecessarily stresses the lifetime of
that sector.<br/>
Bit2=1 seems to be intended to indicate write errors. However, the write
command always seems to finish without setting that bit. Instead, the error
flag may get set on the NEXT command.<br/>
Note: Some (not all) non-sony cards also have Bit5 of the FLAG byte set.<br/>

#### Timings
IRQ7 is usually triggered circa 1500 cycles after sending a byte (counted from
the beginning of the first bit). There are two exceptions. The last byte
doesn't trigger IRQ7. After the 7th byte of the Read command, an additional
delay of circa 31000 cycles occurs before IRQ7 gets triggered. That extra delay
occurs only on original Sony cards, not on cards from other manufacturers.<br/>
There seem to be no extra delays in the Write command. It seems that the data
is written on the fly, and that one doesn't need to do any write-busy handling.
This is not certain: theoretically, the write shouldn't start until verifying
the checksum, so it couldn't be done on the fly at all.<br/>

#### Notes
Responses in brackets are don't care. (00h) means usually zero. (pre) means
usually equal to the previous command byte (eg. the response to LSB is
MSB).<br/>

Memory cards are reportedly "Flash RAM", but this sounds wrong. They might be
battery backed SRAM, or FRAM, or slower EEPROM or FLASH ROM, or vary from card
to card.<br/>
