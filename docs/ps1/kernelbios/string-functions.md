#   String Functions
#### A(15h) - strcat(dst, src)
`char *strcat(char *dst, const char *src);`<br/>
Appends src to the end of dst. Searches for the ending 00h byte in dst, and copies
src to that address, up to and including the ending 00h byte in src. Returns the
incoming dst value. Refuses to do anything if src or dst is 00000000h (and
returns 0 in that case).<br/>

#### A(16h) - strncat(dst, src, maxlen)
`char *strncat(char *dst, const char *src, size_t maxlen);`<br/>
Same as "strcat", but clipped to "MaxSrc=(min(0,maxlen)+1)" characters, ie. the
total length is max "length(dst)+min(0,maxlen)+1". If src is longer than or equal to
"MaxSrc", then only the first "MaxSrc" chars are copied (with the last byte
being replaced by 00h). If src is shorter, then everything up to the ending 00h
byte gets copied, but without additional padding (unlike in "strncpy").<br/>

#### A(17h) - strcmp(str1, str2)
`int strcmp(const char *str1, const char *str2);`<br/>
Compares the strings up to and including the ending 00h byte. Returns 0 if they are
identical, or otherwise [str1+N]-[str2+N], where N is the location of the first
mismatch, the two bytes are sign-expanded to 32bits before doing the
subtraction. The function rejects str1/str2 values of 00000000h (and returns
0=both are zero, -1=only str1 is zero, and +1=only str2 is zero).<br/>

#### A(18h) - strncmp(str1, str2, maxlen)
`int strncmp(const char *str1, const char *str2, size_t maxlen);`<br/>
Same as "strcmp" but stops after comparing "maxlen" characters (and returns 0
if they did match). If the strings are shorter, then comparison stops at the
ending 00h byte (exactly as for strcmp).<br/>

#### A(19h) - strcpy(dst, src)
`char *strcpy(char *dst, const char *src);`<br/>
Copies data from src to dst, up to and including the ending 00h byte. Refuses to
copy anything if src or dst is 00000000h. Returns the incoming dst address (or
0 if copy was refused).<br/>

#### A(1Ah) - strncpy(dst, src, maxlen)
`char *strncpy(char *dst, const char *src, size_t maxlen);`<br/>
Same as "strcpy", but clipped to "maxlen" characters. If src is longer than or equal
to maxlen, then only the first "maxlen" chars are copied (but without appending
an ending 00h byte to dst). If src is shorter, then the remaining bytes in dst
are padded with 00h bytes.<br/>

#### A(1Bh) - strlen(src)
`size_t strlen(const char *src);`<br/>
Returns the length of the string up to but excluding the ending 00h byte (or 0 when
src is 00000000h).<br/>

#### A(1Ch) - index(src, char)
`char *index(const char *src, int c);`<br/>
#### A(1Dh) - rindex(src, char)
`char *rindex(const char *src, int c);`<br/>
#### A(1Eh) - strchr(src, char)  ;exactly the same as "index"
`char *strchr(const char *src, int c);`<br/>
#### A(1Fh) - strrchr(src, char) ;exactly the same as "rindex"
`char *strrchr(const char *src, int c);`<br/>
Scans for the first (index) or last (rindex) occurrence of char in the string.
Returns the memory address of that occurrence (or 0 if there's no occurrence, or
if src is 00000000h). Char may be 00h (returns the end address of the string).
Note that, despite the function names, the return value is always a memory
address, NOT an index value relative to src.<br/>

#### A(20h) - strpbrk(src, list)
`char *strpbrk(const char *src, const char *list);`<br/>
Scans for the first occurrence of a character that is contained in the list. The
list contains whatever desired characters, terminated by 00h.<br/>
Returns the address of that occurrence, or 0 if there was none. BUG: If there
was no occurrence, it returns 0 only if src[0]=00h, and otherwise returns the
incoming "src" value (which is the SAME return value as when an occurrence did
occur on 1st character).<br/>

#### A(21h) - strspn(src, list)
`size_t strspn(const char *src, const char *list);`<br/>
#### A(22h) - strcspn(src, list)
`size_t strcspn(const char *src, const char *list);`<br/>
Scans for the first occurrence of a character that isn't (strspn), or that is
(strcspn) contained in the list. The list contains whatever desired characters,
terminated by 00h.<br/>
Returns the index (relative to src) of that occurrence. If there was no
occurrence, then it returns the length of src. Those silly return values do not
actually indicate if an occurrence has been found or not (unless one checks for
[src+index]=00h or so).<br/>
```
  strspn("aabxaaaa","a")  returns 2
  strcspn("aabxaaaa","a") returns 0
```

#### A(23h) - strtok(src, list) ;first call
`char *strtok(char *src, const char *list);`<br/>
#### A(23h) - strtok(0, list) ;further call(s)
`char *strtok(char *src, const char *list);`<br/>
Used to split a string into fragments, list contains a list of characters that
are to be treated as separators, terminated by 00h.<br/>
The first call copies the incoming string to a buffer in the BIOS variables
area (the buffer size is 100h bytes, so the string should be max 255 bytes
long, plus the ending 00h byte, otherwise the function destroys other BIOS
variables), it does then search for the first fragment, starting at the beginning of
the buffer. Further calls (with src=00000000h) are searching for further fragments,
starting at the buffer address from the previous call. The internal buffer is
used only for strtok, so its contents (and the returned string fragments)
remain intact until a new first call to strtok takes place.<br/>
The separate fragments are processed by searching for the first separator, starting
at the current buffer address, the separator is then replaced by a 00h byte,
and the old buffer address is returned to the caller. Moreover, the function
tries to skip all continuously following separators, until reaching a
non-separator, and does memorize that address for the next call.<br/>
BUG: That skipping is broken. If list contains only one character, then it also
skips the first character of the next fragment. If list contains two different
characters, then additional separators aren't skipped, and are returned as empty
fragments.<br/>
```
  ",,TEXT,,,END"   with list=","  returns "", "EXT", "ND"
  "a,b,c"          with list=","  returns "a", ""
  "one two  three" with list=" "  returns "one", "wo", "hree"
  ",,TEXT,,,END"   with list=",." returns "", "", "TEXT", "", "", "END"
```
Once there are no more fragments, then 00000000h is returned. But the
function may also run past the end of the string first, and return garbage
fragments from the memory after it, including leftovers of older strings. Of the
strings above, the 3rd did so on both tested consoles (SCPH-1000 and SCPH-7001),
the 1st and 4th only on the SCPH-7001.<br/>

#### A(24h) - strstr(str, substr) - buggy
`char *strstr(const char *str, const char *substr);`<br/>
Scans for the first occurrence of substr in the string. Returns the memory
address of that occurrence (or 0 if it was unable to find an occurrence).<br/>
BUG: After rejecting incomplete matches, the function doesn't fall back to the
old str address plus 1, but does rather continue at the current str address.
Eg. it doesn't find substr="aab" in str="aaab" (in that example, it does merely
realize that "aab"&lt;\>"aaa" and then that "aab"&lt;\>"b").<br/>
An empty substr is never found (the return value is 0, unlike in the C standard,
where it'd be str).<br/>
