# 9. Library Reference

Sources: `sys/include/*.h` (signatures), `sys/src/lib*` (behaviour). The signatures below are extracted from the headers, so they are the declared interface. Functions provided only as macros are not listed.

## 9.0 General rules

- Whoever receives newly allocated memory frees it, once, with the matching function.
- A pointer into a static buffer or into your own argument must not be freed. Functions using static buffers are not safe to call from several procs.
- `nil` or -1 means failure; read `%r` immediately.
- In the tables, the "Memory" column is filled for every pointer-returning function of the libraries in 9.1–9.13. "—" means the result is a value, with nothing to free. For libraries from 9.14 on, only signatures and a library-level rule are given: read the source before relying on ownership.
- Link order is automatic through `#pragma lib`.

## 9.1 libc (`<libc.h>`)

The C library: system calls, memory, strings, time, formatting, UTF, networking, locks.

**Returns and errors:** System calls return -1 on error and set the error string (`%r`). Pointer functions return `nil` on error.

| Signature | Memory |
|---|---|
| `void* memccpy(void*, void*, int, ulong);` | pointer into an argument; do not free separately |
| `void* memset(void*, int, uintptr);` | pointer into an argument; do not free separately |
| `int memcmp(void*, void*, ulong);` | — |
| `void* memcpy(void*, void*, ulong);` | pointer into an argument; do not free separately |
| `void* memmove(void*, void*, ulong);` | pointer into an argument; do not free separately |
| `void* memchr(void*, int, ulong);` | pointer into an argument; do not free separately |
| `char* strcat(char*, char*);` | pointer into an argument; do not free separately |
| `char* strchr(char*, int);` | pointer into an argument; do not free separately |
| `int strcmp(char*, char*);` | — |
| `char* strcpy(char*, char*);` | pointer into an argument; do not free separately |
| `char* strecpy(char*, char*, char*);` | pointer into an argument; do not free separately |
| `char* strdup(char*);` | new memory; caller calls `free` |
| `char* strncat(char*, char*, long);` | pointer into an argument; do not free separately |
| `char* strncpy(char*, char*, long);` | pointer into an argument; do not free separately |
| `int strncmp(char*, char*, long);` | — |
| `char* strpbrk(char*, char*);` | pointer into an argument; do not free separately |
| `char* strrchr(char*, int);` | pointer into an argument; do not free separately |
| `char* strtok(char*, char*);` | pointer into an argument; do not free separately |
| `long strlen(char*);` | — |
| `long strspn(char*, char*);` | — |
| `long strcspn(char*, char*);` | — |
| `char* strstr(char*, char*);` | pointer into an argument; do not free separately |
| `int cistrncmp(char*, char*, int);` | — |
| `int cistrcmp(char*, char*);` | — |
| `char* cistrstr(char*, char*);` | pointer into an argument; do not free separately |
| `int tokenize(char*, char**, int);` | modifies the input string; the fields point into it |
| `uint begeth(void *vp);` | — |
| `uint begetl(void *vp);` | — |
| `uvlong begetvl(void *vp);` | — |
| `void* beputh(void *vp, ushort l);` | pointer into an argument; do not free separately |
| `void* beputl(void *vp, ulong l);` | pointer into an argument; do not free separately |
| `void* beputvl(void *vp, uvlong l);` | pointer into an argument; do not free separately |
| `uint legeth(void *vp);` | — |
| `uint legetl(void *vp);` | — |
| `uvlong legetvl(void *vp);` | — |
| `void* leputh(void *vp, ushort l);` | pointer into an argument; do not free separately |
| `void* leputl(void *vp, ulong l);` | pointer into an argument; do not free separately |
| `void* leputvl(void *vp, uvlong l);` | pointer into an argument; do not free separately |
| `int runetochar(char*, Rune*);` | — |
| `int chartorune(Rune*, char*);` | — |
| `int runelen(long);` | — |
| `int runenlen(Rune*, int);` | — |
| `int fullrune(char*, int);` | — |
| `int utflen(char*);` | — |
| `int utfnlen(char*, long);` | — |
| `char* utfrune(char*, long);` | pointer into an argument; do not free separately |
| `char* utfrrune(char*, long);` | pointer into an argument; do not free separately |
| `char* utfutf(char*, char*);` | pointer into an argument; do not free separately |
| `char* utfecpy(char*, char*, char*);` | pointer into an argument; do not free separately |
| `Rune* runestrcat(Rune*, Rune*);` | pointer into an argument; do not free separately |
| `Rune* runestrchr(Rune*, Rune);` | pointer into an argument; do not free separately |
| `int runestrcmp(Rune*, Rune*);` | — |
| `Rune* runestrcpy(Rune*, Rune*);` | pointer into an argument; do not free separately |
| `Rune* runestrncpy(Rune*, Rune*, long);` | pointer into an argument; do not free separately |
| `Rune* runestrecpy(Rune*, Rune*, Rune*);` | pointer into an argument; do not free separately |
| `Rune* runestrdup(Rune*);` | new memory; caller calls `free` |
| `Rune* runestrncat(Rune*, Rune*, long);` | pointer into an argument; do not free separately |
| `int runestrncmp(Rune*, Rune*, long);` | — |
| `Rune* runestrrchr(Rune*, Rune);` | pointer into an argument; do not free separately |
| `long runestrlen(Rune*);` | — |
| `Rune* runestrstr(Rune*, Rune*);` | pointer into an argument; do not free separately |
| `Rune tolowerrune(Rune);` | — |
| `Rune totitlerune(Rune);` | — |
| `Rune toupperrune(Rune);` | — |
| `Rune tobaserune(Rune);` | — |
| `int isalpharune(Rune);` | — |
| `int isbaserune(Rune);` | — |
| `int isdigitrune(Rune);` | — |
| `int islowerrune(Rune);` | — |
| `int isspacerune(Rune);` | — |
| `int istitlerune(Rune);` | — |
| `int isupperrune(Rune);` | — |
| `void* malloc(uintptr);` | new memory; caller calls `free`; `nil` on failure |
| `void* mallocz(uintptr, int);` | new memory; caller calls `free`; `nil` on failure |
| `void free(void*);` | — |
| `uintptr msize(void*);` | — |
| `void* mallocalign(uintptr, uintptr, vlong, uintptr);` | new memory; caller calls `free`; `nil` on failure |
| `void* calloc(uintptr, uintptr);` | new memory; caller calls `free`; `nil` on failure |
| `void* realloc(void*, uintptr);` | new or same block; on `nil` the old block is still valid and still yours |
| `void setmalloctag(void*, uintptr);` | — |
| `void setrealloctag(void*, uintptr);` | — |
| `uintptr getmalloctag(void*);` | — |
| `uintptr getrealloctag(void*);` | — |
| `void* malloctopoolblock(void*);` | allocator internal |
| `int print(char*, ...);` | — |
| `char* seprint(char*, char*, char*, ...);` | pointer into an argument; do not free separately |
| `char* vseprint(char*, char*, char*, va_list);` | pointer into an argument; do not free separately |
| `int snprint(char*, int, char*, ...);` | — |
| `int vsnprint(char*, int, char*, va_list);` | — |
| `char* smprint(char*, ...);` | new memory; caller calls `free` |
| `char* vsmprint(char*, va_list);` | new memory; caller calls `free` |
| `int sprint(char*, char*, ...);` | — |
| `int fprint(int, char*, ...);` | — |
| `int vfprint(int, char*, va_list);` | — |
| `int runesprint(Rune*, char*, ...);` | — |
| `int runesnprint(Rune*, int, char*, ...);` | — |
| `int runevsnprint(Rune*, int, char*, va_list);` | — |
| `Rune* runeseprint(Rune*, Rune*, char*, ...);` | pointer into an argument; do not free separately |
| `Rune* runevseprint(Rune*, Rune*, char*, va_list);` | pointer into an argument; do not free separately |
| `Rune* runesmprint(char*, ...);` | new memory; caller calls `free` |
| `Rune* runevsmprint(char*, va_list);` | new memory; caller calls `free` |
| `int fmtfdinit(Fmt*, int, char*, int);` | — |
| `int fmtfdflush(Fmt*);` | — |
| `int fmtstrinit(Fmt*);` | — |
| `char* fmtstrflush(Fmt*);` | the accumulated string; caller frees |
| `int runefmtstrinit(Fmt*);` | — |
| `Rune* runefmtstrflush(Fmt*);` | the accumulated string; caller frees |
| `int fmtinstall(int, int (*)(Fmt*));` | — |
| `int dofmt(Fmt*, char*);` | — |
| `int dorfmt(Fmt*, Rune*);` | — |
| `int fmtprint(Fmt*, char*, ...);` | — |
| `int fmtvprint(Fmt*, char*, va_list);` | — |
| `int fmtrune(Fmt*, int);` | — |
| `int fmtstrcpy(Fmt*, char*);` | — |
| `int fmtrunestrcpy(Fmt*, Rune*);` | — |
| `int errfmt(Fmt *f);` | — |
| `char *unquotestrdup(char*);` | new memory; caller calls `free` |
| `Rune *unquoterunestrdup(Rune*);` | new memory; caller calls `free` |
| `char *quotestrdup(char*);` | new memory; caller calls `free` |
| `Rune *quoterunestrdup(Rune*);` | new memory; caller calls `free` |
| `int quotestrfmt(Fmt*);` | — |
| `int quoterunestrfmt(Fmt*);` | — |
| `void quotefmtinstall(void);` | — |
| `int (*doquote)(int);` | — |
| `int needsrcquote(int);` | — |
| `void srand(long);` | — |
| `int rand(void);` | — |
| `int nrand(int);` | — |
| `long lrand(void);` | — |
| `long lnrand(long);` | — |
| `double frand(void);` | — |
| `ulong truerand(void);` | — |
| `ulong ntruerand(ulong);` | — |
| `ulong getfcr(void);` | — |
| `void setfsr(ulong);` | — |
| `ulong getfsr(void);` | — |
| `void setfcr(ulong);` | — |
| `double NaN(void);` | — |
| `double Inf(int);` | — |
| `int isNaN(double);` | — |
| `int isInf(double, int);` | — |
| `ulong umuldiv(ulong, ulong, ulong);` | — |
| `long muldiv(long, long, long);` | — |
| `double pow(double, double);` | — |
| `double atan2(double, double);` | — |
| `double fabs(double);` | — |
| `double atan(double);` | — |
| `double log(double);` | — |
| `double log10(double);` | — |
| `double exp(double);` | — |
| `double floor(double);` | — |
| `double ceil(double);` | — |
| `double hypot(double, double);` | — |
| `double sin(double);` | — |
| `double cos(double);` | — |
| `double tan(double);` | — |
| `double asin(double);` | — |
| `double acos(double);` | — |
| `double sinh(double);` | — |
| `double cosh(double);` | — |
| `double tanh(double);` | — |
| `double sqrt(double);` | — |
| `double fmod(double, double);` | — |
| `Tm* gmtime(long);` | static `Tm`; do not free |
| `Tm* localtime(long);` | static `Tm`; do not free |
| `char* asctime(Tm*);` | static buffer; do not free; overwritten by the next call |
| `char* ctime(long);` | static buffer; do not free; overwritten by the next call |
| `double cputime(void);` | — |
| `long times(long*);` | — |
| `long tm2sec(Tm*);` | — |
| `vlong nsec(void);` | — |
| `void cycles(uvlong*);` | — |
| `void _assert(char*);` | — |
| `int abs(int);` | — |
| `int atexit(void(*)(void));` | — |
| `void atexitdont(void(*)(void));` | — |
| `int atnotify(int(*)(void*, char*), int);` | — |
| `double atof(char*);` | — |
| `int atoi(char*);` | — |
| `long atol(char*);` | — |
| `vlong atoll(char*);` | — |
| `double charstod(int(*)(void*), void*);` | — |
| `char* cleanname(char*);` | pointer into an argument; do not free separately |
| `int decrypt(void*, void*, int);` | — |
| `int encrypt(void*, void*, int);` | — |
| `int dec64(uchar*, int, char*, int);` | — |
| `int enc64(char*, int, uchar*, int);` | — |
| `int dec32(uchar*, int, char*, int);` | — |
| `int enc32(char*, int, uchar*, int);` | — |
| `int dec16(uchar*, int, char*, int);` | — |
| `int enc16(char*, int, uchar*, int);` | — |
| `int encodefmt(Fmt*);` | — |
| `void exits(char*);` | — |
| `double frexp(double, int*);` | — |
| `uintptr getcallerpc(void*);` | — |
| `char* getenv(char*);` | new memory; caller calls `free` |
| `int getfields(char*, char**, int, int, char*);` | modifies the input string; the fields point into it |
| `int gettokens(char *, char **, int, char *);` | modifies the input string; the fields point into it |
| `char* getuser(void);` | static buffer; do not free; overwritten by the next call |
| `char* getwd(char*, int);` | returns your `buf`, or `nil` |
| `int iounit(int);` | — |
| `long labs(long);` | — |
| `double ldexp(double, int);` | — |
| `void longjmp(jmp_buf, int);` | — |
| `char* mktemp(char*);` | rewrites the argument in place |
| `double modf(double, double*);` | — |
| `int netcrypt(void*, void*, int);` | — |
| `void notejmp(void*, jmp_buf, int);` | — |
| `void perror(char*);` | — |
| `int postnote(int, int, char *);` | — |
| `double pow10(int);` | — |
| `void procsetname(char*, ...);` | — |
| `int putenv(char*, char*);` | — |
| `void qsort(void*, long, long, int (*)(void*, void*));` | — |
| `int setjmp(jmp_buf);` | — |
| `double strtod(char*, char**);` | — |
| `long strtol(char*, char**, int);` | — |
| `ulong strtoul(char*, char**, int);` | — |
| `vlong strtoll(char*, char**, int);` | — |
| `uvlong strtoull(char*, char**, int);` | — |
| `void sysfatal(char*, ...);` | — |
| `void syslog(int, char*, char*, ...);` | — |
| `ulong time(long*);` | — |
| `int tolower(int);` | — |
| `int toupper(int);` | — |
| `void prof(void (*fn)(void*), void *arg, int entries, int what);` | — |
| `long ainc(long*);` | — |
| `long adec(long*);` | — |
| `int cas32(u32int*, u32int, u32int);` | — |
| `int casp(void**, void*, void*);` | — |
| `int casl(ulong*, ulong, ulong);` | — |
| `int _tas(int*);` | — |
| `void lock(Lock*);` | — |
| `void unlock(Lock*);` | — |
| `int canlock(Lock*);` | — |
| `void qlock(QLock*);` | — |
| `void qunlock(QLock*);` | — |
| `int canqlock(QLock*);` | — |
| `void _qlockinit(void* (*)(void*, void*));` | — |
| `void rlock(RWLock*);` | — |
| `void runlock(RWLock*);` | — |
| `int canrlock(RWLock*);` | — |
| `void wlock(RWLock*);` | — |
| `void wunlock(RWLock*);` | — |
| `int canwlock(RWLock*);` | — |
| `void rsleep(Rendez*);` | — |
| `int rwakeup(Rendez*);` | — |
| `int rwakeupall(Rendez*);` | — |
| `void** privalloc(void);` | per-process slot; release with `privfree` |
| `void privfree(void**);` | — |
| `int accept(int, char*);` | — |
| `int announce(char*, char*);` | — |
| `int dial(char*, char*, char*, int*);` | — |
| `void setnetmtpt(char*, int, char*);` | — |
| `int hangup(int);` | — |
| `int listen(char*, char*);` | — |
| `char* netmkaddr(char*, char*, char*);` | static buffer; do not free; overwritten by the next call |
| `int reject(int, char*, char*);` | — |
| `int pushssl(int, char*, char*, char*, int*);` | — |
| `int pushtls(int, char*, char*, int, char*, char*);` | — |
| `NetConnInfo* getnetconninfo(char*, int);` | release with `freenetconninfo` |
| `void freenetconninfo(NetConnInfo*);` | — |
| `void _exits(char*);` | — |
| `void abort(void);` | — |
| `int access(char*, int);` | — |
| `long alarm(ulong);` | — |
| `int await(char*, int);` | — |
| `int bind(char*, char*, int);` | — |
| `int brk(void*);` | — |
| `int chdir(char*);` | — |
| `int close(int);` | — |
| `int create(char*, int, ulong);` | — |
| `int dup(int, int);` | — |
| `int errstr(char*, uint);` | — |
| `int exec(char*, char*[]);` | — |
| `int execl(char*, ...);` | — |
| `int fork(void);` | — |
| `int rfork(int);` | — |
| `int fauth(int, char*);` | — |
| `int fstat(int, uchar*, int);` | — |
| `int fwstat(int, uchar*, int);` | — |
| `int fversion(int, int, char*, int);` | — |
| `int mount(int, int, char*, int, char*);` | — |
| `int unmount(char*, char*);` | — |
| `int noted(int);` | — |
| `int notify(void(*)(void*, char*));` | — |
| `int open(char*, int);` | — |
| `int fd2path(int, char*, int);` | — |
| `int pipe(int*);` | — |
| `long pread(int, void*, long, vlong);` | — |
| `long preadv(int, IOchunk*, int, vlong);` | — |
| `long pwrite(int, void*, long, vlong);` | — |
| `long pwritev(int, IOchunk*, int, vlong);` | — |
| `long read(int, void*, long);` | — |
| `long readn(int, void*, long);` | — |
| `long readv(int, IOchunk*, int);` | — |
| `int remove(char*);` | — |
| `void* sbrk(ulong);` | address of memory managed by the kernel; do not free |
| `long oseek(int, long, int);` | — |
| `vlong seek(int, vlong, int);` | — |
| `void* segattach(int, char*, void*, ulong);` | address of a segment; release with `segdetach` |
| `void* segbrk(void*, void*);` | address of memory managed by the kernel; do not free |
| `int segdetach(void*);` | — |
| `int segflush(void*, ulong);` | — |
| `int segfree(void*, ulong);` | — |
| `int semacquire(long*, int);` | — |
| `long semrelease(long*, long);` | — |
| `int sleep(long);` | — |
| `int stat(char*, uchar*, int);` | — |
| `int tsemacquire(long*, ulong);` | — |
| `Waitmsg* wait(void);` | `Waitmsg`; one `free` releases it; `nil` if no children |
| `int waitpid(void);` | — |
| `long write(int, void*, long);` | — |
| `long writev(int, IOchunk*, int);` | — |
| `int wstat(char*, uchar*, int);` | — |
| `void* rendezvous(void*, void*);` | value passed by the peer; `~0` on interruption |
| `Dir* dirstat(char*);` | `Dir` with strings in the same block; one `free` |
| `Dir* dirfstat(int);` | `Dir` with strings in the same block; one `free` |
| `int dirwstat(char*, Dir*);` | — |
| `int dirfwstat(int, Dir*);` | — |
| `long dirread(int, Dir**);` | stores a `Dir` array in `*d`; one `free` of the array releases it (names included) |
| `void nulldir(Dir*);` | — |
| `long dirreadall(int, Dir**);` | stores a `Dir` array in `*d`; one `free` of the array releases it (names included) |
| `int getpid(void);` | — |
| `int getppid(void);` | — |
| `void rerrstr(char*, uint);` | — |
| `char* sysname(void);` | static buffer; do not free; overwritten by the next call |
| `void werrstr(char*, ...);` | — |

## 9.2 libbio (`<bio.h>`)

Buffered I/O.

**Returns and errors:** `Bopen`/`Bfdopen` return `nil` on error; other functions return a negative value (`Beof`) on error or end of file. A `Biobuf` you declare yourself is set up with `Binit` and closed with `Bterm`; `Bterm` does not close its descriptor in that case.

| Signature | Memory |
|---|---|
| `int Bbuffered(Biobufhdr*);` | — |
| `int Bfildes(Biobufhdr*);` | — |
| `int Bflush(Biobufhdr*);` | — |
| `int Bgetc(Biobufhdr*);` | — |
| `int Bgetd(Biobufhdr*, double*);` | — |
| `long Bgetrune(Biobufhdr*);` | — |
| `int Binit(Biobuf*, int, int);` | — |
| `int Binits(Biobufhdr*, int, int, uchar*, int);` | — |
| `int Blinelen(Biobufhdr*);` | — |
| `vlong Boffset(Biobufhdr*);` | — |
| `Biobuf* Bopen(char*, int);` | `Biobuf`; release with `Bterm` (flushes, closes, frees) |
| `Biobuf* Bfdopen(int, int);` | `Biobuf`; release with `Bterm` (flushes, closes, frees) |
| `int Bprint(Biobufhdr*, char*, ...);` | — |
| `int Bvprint(Biobufhdr*, char*, va_list);` | — |
| `int Bputc(Biobufhdr*, int);` | — |
| `int Bputrune(Biobufhdr*, long);` | — |
| `void* Brdline(Biobufhdr*, int);` | pointer into the buffer; valid until the next read on this `Biobuf`; not NUL terminated, use `Blinelen` |
| `char* Brdstr(Biobufhdr*, int, int);` | new memory; caller calls `free` |
| `long Bread(Biobufhdr*, void*, long);` | — |
| `vlong Bseek(Biobufhdr*, vlong, int);` | — |
| `int Bterm(Biobufhdr*);` | — |
| `int Bungetc(Biobufhdr*);` | — |
| `int Bungetrune(Biobufhdr*);` | — |
| `long Bwrite(Biobufhdr*, void*, long);` | — |

## 9.3 libthread (`<thread.h>`)

Threads, procs and channels (section 5.2).

**Returns and errors:** `send`/`recv` return 1 on success and -1 if interrupted or the channel closed. Creation functions return an id; check for failure.

| Signature | Memory |
|---|---|
| `int alt(Alt alts[]);` | — |
| `int chanclose(Channel*);` | — |
| `int chanclosing(Channel *c);` | — |
| `Channel*chancreate(int elemsize, int bufsize);` | release with `chanfree` |
| `int chaninit(Channel *c, int elemsize, int elemcnt);` | — |
| `void chanfree(Channel *c);` | — |
| `int chanprint(Channel *, char *, ...);` | — |
| `long decref(Ref *r);` | — |
| `void incref(Ref *r);` | — |
| `int nbrecv(Channel *c, void *v);` | — |
| `void* nbrecvp(Channel *c);` | pointer the sender passed; ownership follows your protocol; `nil` if none or interrupted |
| `ulong nbrecvul(Channel *c);` | — |
| `int nbsend(Channel *c, void *v);` | — |
| `int nbsendp(Channel *c, void *v);` | — |
| `int nbsendul(Channel *c, ulong v);` | — |
| `void needstack(int);` | — |
| `int proccreate(void (*f)(void *arg), void *arg, uint stacksize);` | — |
| `int procrfork(void (*f)(void *arg), void *arg, uint stacksize, int flag);` | — |
| `void** procdata(void);` | address of a per-thread/per-proc slot; do not free |
| `void procexec(Channel *, char *, char *[]);` | — |
| `void procexecl(Channel *, char *, ...);` | — |
| `int recv(Channel *c, void *v);` | — |
| `void* recvp(Channel *c);` | pointer the sender passed; ownership follows your protocol; `nil` if none or interrupted |
| `ulong recvul(Channel *c);` | — |
| `int send(Channel *c, void *v);` | — |
| `int sendp(Channel *c, void *v);` | — |
| `int sendul(Channel *c, ulong v);` | — |
| `int threadcreate(void (*f)(void *arg), void *arg, uint stacksize);` | — |
| `void** threaddata(void);` | address of a per-thread/per-proc slot; do not free |
| `void threadexits(char *);` | — |
| `void threadexitsall(char *);` | — |
| `int threadgetgrp(void);` | — |
| `char* threadgetname(void);` | owned by the thread; do not free |
| `void threadint(int);` | — |
| `void threadintgrp(int);` | — |
| `void threadkill(int);` | — |
| `void threadkillgrp(int);` | — |
| `void threadmain(int argc, char *argv[]);` | — |
| `void threadnonotes(void);` | — |
| `int threadspawn(int[3], char*, char*[]);` | — |
| `int threadspawnl(int[3], char*, ...);` | — |
| `int threadnotify(int (*f)(void*, char*), int in);` | — |
| `int threadid(void);` | — |
| `int threadpid(int);` | — |
| `int threadsetgrp(int);` | — |
| `void threadsetname(char *fmt, ...);` | — |
| `Channel*threadwaitchan(void);` | channel owned by libthread |
| `int tprivalloc(void);` | — |
| `void tprivfree(int);` | — |
| `void **tprivaddr(int);` | per-thread slot; release with `tprivfree` |
| `void yield(void);` | — |
| `Ioproc* ioproc(void);` | release with `closeioproc` |
| `void closeioproc(Ioproc*);` | — |
| `void iointerrupt(Ioproc*);` | — |
| `int ioclose(Ioproc*, int);` | — |
| `int iodial(Ioproc*, char*, char*, char*, int*);` | — |
| `int ioopen(Ioproc*, char*, int);` | — |
| `long ioread(Ioproc*, int, void*, long);` | — |
| `long ioreadn(Ioproc*, int, void*, long);` | — |
| `long iowrite(Ioproc*, int, void*, long);` | — |
| `int iosleep(Ioproc*, long);` | — |
| `long iocall(Ioproc*, long (*)(va_list*), ...);` | — |
| `void ioret(Ioproc*, int);` | — |

## 9.4 lib9p (`<9p.h>`)

9P server framework (section 3.4).

**Returns and errors:** Server callbacks return nothing: they answer with `respond`. A `Req` is owned by the library and is invalid after `respond`.

| Signature | Memory |
|---|---|
| `Intmap* allocmap(void (*inc)(void*));` | release with `freemap` |
| `void freemap(Intmap*, void (*destroy)(void*));` | — |
| `void* lookupkey(Intmap*, ulong);` | your stored value, with a reference added by the map’s `inc` |
| `void* insertkey(Intmap*, ulong, void*);` | previous value for the key, or `nil`; you manage it |
| `int caninsertkey(Intmap*, ulong, void*);` | — |
| `void* deletekey(Intmap*, ulong);` | the removed value; you release it |
| `Fidpool* allocfidpool(void (*destroy)(Fid*));` | release with `freefidpool` |
| `void freefidpool(Fidpool*);` | — |
| `Fid* allocfid(Fidpool*, ulong);` | reference counted; release with `closefid`/`closereq` |
| `Fid* lookupfid(Fidpool*, ulong);` | reference counted; release with `closefid`/`closereq` |
| `void closefid(Fid*);` | — |
| `Fid* removefid(Fidpool*, ulong);` | removed from pool; you hold a reference to close |
| `Reqpool* allocreqpool(void (*destroy)(Req*));` | release with `freereqpool` |
| `void freereqpool(Reqpool*);` | — |
| `Req* allocreq(Reqpool*, ulong);` | reference counted; release with `closefid`/`closereq` |
| `Req* lookupreq(Reqpool*, ulong);` | reference counted; release with `closefid`/`closereq` |
| `void closereq(Req*);` | — |
| `Req* removereq(Reqpool*, ulong);` | removed from pool; you hold a reference to close |
| `void dirread9p(Req*, Dirgen*, void*);` | — |
| `Tree* alloctree(char*, char*, ulong, void(*destroy)(File*));` | release with `freetree` |
| `void freetree(Tree*);` | — |
| `File* createfile(File*, char*, char*, ulong, void*);` | `File` reference; release with `closefile` |
| `int removefile(File*);` | — |
| `void closefile(File*);` | — |
| `File* walkfile(File*, char*);` | `File` reference; release with `closefile` |
| `Readdir* opendirfile(File*);` | release with `closedirfile` |
| `long readdirfile(Readdir*, uchar*, long);` | — |
| `void closedirfile(Readdir*);` | — |
| `Cmdbuf* parsecmd(char *a, int n);` | new memory; caller calls `free` (aborts on failure for the `e…9p` forms) |
| `void respondcmderror(Req*, Cmdbuf*, char*, ...);` | — |
| `Cmdtab* lookupcmd(Cmdbuf*, Cmdtab*, int);` | pointer into your command table |
| `void srv(Srv*);` | — |
| `void postmountsrv(Srv*, char*, char*, int);` | — |
| `void _postmountsrv(Srv*, char*, char*, int);` | — |
| `void listensrv(Srv*, char*);` | — |
| `void _listensrv(Srv*, char*);` | — |
| `int postfd(char*, int);` | — |
| `void respond(Req*, char*);` | — |
| `void responderror(Req*);` | — |
| `void threadpostmountsrv(Srv*, char*, char*, int);` | — |
| `void threadlistensrv(Srv *s, char *addr);` | — |
| `int hasperm(File*, char*, int);` | — |
| `void* emalloc9p(uintptr);` | new memory; caller calls `free` (aborts on failure for the `e…9p` forms) |
| `void* erealloc9p(void*, uintptr);` | new memory; caller calls `free` (aborts on failure for the `e…9p` forms) |
| `char* estrdup9p(char*);` | new memory; caller calls `free` (aborts on failure for the `e…9p` forms) |
| `void readstr(Req*, char*);` | — |
| `void readbuf(Req*, void*, long);` | — |
| `void walkandclone(Req*, char*(*walk1)(Fid*,char*,void*), char*(*clone)(Fid*,Fid*,void*), void*);` | — |
| `void auth9p(Req*);` | — |
| `void authread(Req*);` | — |
| `void authwrite(Req*);` | — |
| `void authdestroy(Fid*);` | — |
| `int authattach(Req*);` | — |
| `void (*_forker)(void (*)(void*), void*, int);` | — |

## 9.5 libsec (`<libsec.h>`)

Cryptography, certificates and TLS.

**Returns and errors:** Wipe keys and passwords (`memset`) before freeing them. Compare MACs in constant time (`tsmemcmp`). Prefer SHA-2, AES-GCM/ChaCha and current TLS; MD4, MD5, RC4 and DES exist for old protocols.

| Signature | Memory |
|---|---|
| `void aes_encrypt(ulong rk[], int Nr, uchar pt[16], uchar ct[16]);` | — |
| `void aes_decrypt(ulong rk[], int Nr, uchar ct[16], uchar pt[16]);` | — |
| `void setupAESstate(AESstate *s, uchar key[], int keybytes, uchar *ivec);` | — |
| `void aesCBCencrypt(uchar *p, int len, AESstate *s);` | — |
| `void aesCBCdecrypt(uchar *p, int len, AESstate *s);` | — |
| `void aesCTRdecrypt(uchar *p, int len, AESstate *s);` | — |
| `void aesCTRencrypt(uchar *p, int len, AESstate *s);` | — |
| `void setupAESXCBCstate(AESstate *s);` | — |
| `uchar* aesXCBCmac(uchar *p, int len, AESstate *s);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `void setupAESGCMstate(AESGCMstate *s, uchar *key, int keylen, uchar *iv, int ivlen);` | — |
| `void aesgcm_setiv(AESGCMstate *s, uchar *iv, int ivlen);` | — |
| `void aesgcm_encrypt(uchar *dat, ulong ndat, uchar *aad, ulong naad, uchar tag[16], AESGCMstate *s);` | — |
| `int aesgcm_decrypt(uchar *dat, ulong ndat, uchar *aad, ulong naad, uchar tag[16], AESGCMstate *s);` | — |
| `void setupBFstate(BFstate *s, uchar key[], int keybytes, uchar *ivec);` | — |
| `void bfCBCencrypt(uchar*, int, BFstate*);` | — |
| `void bfCBCdecrypt(uchar*, int, BFstate*);` | — |
| `void bfECBencrypt(uchar*, int, BFstate*);` | — |
| `void bfECBdecrypt(uchar*, int, BFstate*);` | — |
| `void setupChachastate(Chachastate*, uchar*, usize, uchar*, ulong, int);` | — |
| `void chacha_setiv(Chachastate *, uchar*);` | — |
| `void chacha_setblock(Chachastate*, u64int);` | — |
| `void chacha_encrypt(uchar*, usize, Chachastate*);` | — |
| `void chacha_encrypt2(uchar*, uchar*, usize, Chachastate*);` | — |
| `void hchacha(uchar h[32], uchar *key, ulong keylen, uchar nonce[16], int rounds);` | — |
| `void ccpoly_encrypt(uchar *dat, ulong ndat, uchar *aad, ulong naad, uchar tag[16], Chachastate *cs);` | — |
| `int ccpoly_decrypt(uchar *dat, ulong ndat, uchar *aad, ulong naad, uchar tag[16], Chachastate *cs);` | — |
| `void setupDESstate(DESstate *s, uchar key[8], uchar *ivec);` | — |
| `void des_key_setup(uchar[8], ulong[32]);` | — |
| `void block_cipher(ulong*, uchar*, int);` | — |
| `void desCBCencrypt(uchar*, int, DESstate*);` | — |
| `void desCBCdecrypt(uchar*, int, DESstate*);` | — |
| `void desECBencrypt(uchar*, int, DESstate*);` | — |
| `void desECBdecrypt(uchar*, int, DESstate*);` | — |
| `void des56to64(uchar *k56, uchar *k64);` | — |
| `void des64to56(uchar *k64, uchar *k56);` | — |
| `void key_setup(uchar[7], ulong[32]);` | — |
| `void setupDES3state(DES3state *s, uchar key[3][8], uchar *ivec);` | — |
| `void triple_block_cipher(ulong keys[3][32], uchar*, int);` | — |
| `void des3CBCencrypt(uchar*, int, DES3state*);` | — |
| `void des3CBCdecrypt(uchar*, int, DES3state*);` | — |
| `void des3ECBencrypt(uchar*, int, DES3state*);` | — |
| `void des3ECBdecrypt(uchar*, int, DES3state*);` | — |
| `DigestState* md4(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* md5(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* sha1(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* sha2_224(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* sha2_256(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* sha2_384(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* sha2_512(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* aes(uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_x(uchar *p, ulong len, uchar *key, ulong klen, uchar *digest, DigestState *s, DigestState*(*x)(uchar*, ulong, uchar*, DigestState*), int xlen);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_md5(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_sha1(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_sha2_224(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_sha2_256(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_sha2_384(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_sha2_512(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `DigestState* hmac_aes(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `char* md5pickle(MD5state*);` | new memory; caller calls `free` |
| `MD5state* md5unpickle(char*);` | new `DigestState` |
| `char* sha1pickle(SHA1state*);` | new memory; caller calls `free` |
| `SHA1state* sha1unpickle(char*);` | new `DigestState` |
| `DigestState* poly1305(uchar*, ulong, uchar*, ulong, uchar*, DigestState*);` | with `s == nil` allocates the state; passing a `digest` ends the hash and frees an allocated state |
| `void genrandom(uchar *buf, int nbytes);` | — |
| `void prng(uchar *buf, int nbytes);` | — |
| `ulong fastrand(void);` | — |
| `ulong nfastrand(ulong);` | — |
| `void genprime(mpint *p, int n, int accuracy);` | — |
| `void gensafeprime(mpint *p, mpint *alpha, int n, int accuracy);` | — |
| `void genstrongprime(mpint *p, int n, int accuracy);` | — |
| `void DSAprimes(mpint *q, mpint *p, uchar seed[SHA1dlen]);` | — |
| `int probably_prime(mpint *n, int nrep);` | — |
| `int smallprimetest(mpint *p);` | — |
| `void setupRC4state(RC4state*, uchar*, int);` | — |
| `void rc4(RC4state*, uchar*, int);` | — |
| `void rc4skip(RC4state*, int);` | — |
| `void rc4back(RC4state*, int);` | — |
| `RSApriv* rsagen(int nlen, int elen, int rounds);` | release with `rsaprivfree` |
| `RSApriv* rsafill(mpint *n, mpint *e, mpint *d, mpint *p, mpint *q);` | release with `rsaprivfree` |
| `mpint* rsaencrypt(RSApub *k, mpint *in, mpint *out);` | `mpint`; release with `mpfree` (if you pass an output, that is returned) |
| `mpint* rsadecrypt(RSApriv *k, mpint *in, mpint *out);` | `mpint`; release with `mpfree` (if you pass an output, that is returned) |
| `RSApub* rsapuballoc(void);` | release with `rsapubfree` |
| `void rsapubfree(RSApub*);` | — |
| `RSApriv* rsaprivalloc(void);` | release with `rsaprivfree` |
| `void rsaprivfree(RSApriv*);` | — |
| `RSApub* rsaprivtopub(RSApriv*);` | release with `rsapubfree` |
| `RSApub* X509toRSApub(uchar*, int, char*, int);` | release with `rsapubfree` |
| `RSApub* X509reqtoRSApub(uchar*, int, char*, int);` | release with `rsapubfree` |
| `uchar* RSApubtoasn1(RSApub*, int*);` | new memory; caller calls `free` (check the type’s free function where one exists) |
| `RSApub* asn1toRSApub(uchar*, int);` | release with `rsapubfree` |
| `RSApriv* asn1toRSApriv(uchar*, int);` | release with `rsaprivfree` |
| `void asn1dump(uchar *der, int len);` | — |
| `uchar* decodePEM(char *s, char *type, int *len, char **new_s);` | new memory; caller calls `free` (check the type’s free function where one exists) |
| `PEMChain* decodepemchain(char *s, char *type);` | linked list of `PEMChain`; free each node |
| `uchar* X509gen(RSApriv *priv, char *subj, ulong valid[2], int *certlen);` | new memory; caller calls `free` (check the type’s free function where one exists) |
| `uchar* X509req(RSApriv *priv, char *subj, int *certlen);` | new memory; caller calls `free` |
| `char* X509verify(uchar *cert, int ncert, RSApub *pk);` | error string, `nil` on success; check before use |
| `void X509dump(uchar *cert, int ncert);` | — |
| `EGpriv* eggen(int nlen, int rounds);` | release with `egprivfree` |
| `mpint* egencrypt(EGpub *k, mpint *in, mpint *out);` | `mpint` results; `mpfree` |
| `mpint* egdecrypt(EGpriv *k, mpint *in, mpint *out);` | `mpint` results; `mpfree` |
| `EGsig* egsign(EGpriv *k, mpint *m);` | release with `egsigfree` |
| `int egverify(EGpub *k, EGsig *sig, mpint *m);` | — |
| `EGpub* egpuballoc(void);` | release with `egpubfree` |
| `void egpubfree(EGpub*);` | — |
| `EGpriv* egprivalloc(void);` | release with `egprivfree` |
| `void egprivfree(EGpriv*);` | — |
| `EGsig* egsigalloc(void);` | release with `egsigfree` |
| `void egsigfree(EGsig*);` | — |
| `EGpub* egprivtopub(EGpriv*);` | release with `egpubfree` |
| `DSApriv* dsagen(DSApub *opub);` | release with `dsaprivfree` |
| `DSAsig* dsasign(DSApriv *k, mpint *m);` | release with `dsasigfree` |
| `int dsaverify(DSApub *k, DSAsig *sig, mpint *m);` | — |
| `DSApub* dsapuballoc(void);` | release with `dsapubfree` |
| `void dsapubfree(DSApub*);` | — |
| `DSApriv* dsaprivalloc(void);` | release with `dsaprivfree` |
| `void dsaprivfree(DSApriv*);` | — |
| `DSAsig* dsasigalloc(void);` | release with `dsasigfree` |
| `void dsasigfree(DSAsig*);` | — |
| `DSApub* dsaprivtopub(DSApriv*);` | release with `dsapubfree` |
| `DSApriv* asn1toDSApriv(uchar*, int);` | release with `dsaprivfree` |
| `void ecdominit(ECdomain *, void (*init)(mpint *p, mpint *a, mpint *b, mpint *x, mpint *y, mpint *n, mpint *h));` | — |
| `void ecdomfree(ECdomain *);` | — |
| `void ecassign(ECdomain *, ECpoint *old, ECpoint *new);` | — |
| `void ecadd(ECdomain *, ECpoint *a, ECpoint *b, ECpoint *s);` | — |
| `void ecmul(ECdomain *, ECpoint *a, mpint *k, ECpoint *s);` | — |
| `ECpoint* strtoec(ECdomain *, char *, char **, ECpoint *);` | new memory; caller calls `free` (check the type’s free function where one exists) |
| `ECpriv* ecgen(ECdomain *, ECpriv*);` | release the point with the matching EC free function |
| `int ecverify(ECdomain *, ECpoint *);` | — |
| `int ecpubverify(ECdomain *, ECpub *);` | — |
| `void ecdsasign(ECdomain *, ECpriv *, uchar *, int, mpint *, mpint *);` | — |
| `int ecdsaverify(ECdomain *, ECpub *, uchar *, int, mpint *, mpint *);` | — |
| `void base58enc(uchar *, char *, int);` | — |
| `int base58dec(char *, uchar *, int);` | — |
| `ECpub* ecdecodepub(ECdomain *dom, uchar *, int);` | new memory; caller calls `free` (check the type’s free function where one exists) |
| `int ecencodepub(ECdomain *dom, ECpub *, uchar *, int);` | — |
| `void ecpubfree(ECpub *);` | — |
| `ECpub* X509toECpub(uchar *cert, int ncert, char *name, int nname, ECdomain *dom);` | release the point with the matching EC free function |
| `char* X509ecdsaverifydigest(uchar *sig, int siglen, uchar *edigest, int edigestlen, ECdomain *dom, ECpub *pub);` | error string, `nil` on success; check before use |
| `void secp256r1(mpint *p, mpint *a, mpint *b, mpint *x, mpint *y, mpint *n, mpint *h);` | — |
| `void secp384r1(mpint *p, mpint *a, mpint *b, mpint *x, mpint *y, mpint *n, mpint *h);` | — |
| `void curve25519(uchar mypublic[32], uchar secret[32], uchar basepoint[32]);` | — |
| `int x25519(uchar out[32], uchar s[32], uchar u[32]);` | — |
| `void curve25519_dh_new(uchar x[32], uchar y[32]);` | — |
| `int curve25519_dh_finish(uchar x[32], uchar y[32], uchar z[32]);` | — |
| `mpint* dh_new(DHstate *dh, mpint *p, mpint *q, mpint *g);` | `mpint`; `mpfree` |
| `mpint* dh_finish(DHstate *dh, mpint *y);` | `mpint`; `mpfree` |
| `int tlsClient(int fd, TLSconn *c);` | — |
| `int tlsServer(int fd, TLSconn *c);` | — |
| `Thumbprint* initThumbprints(char *ok, char *crl);` | release with `freeThumbprints` |
| `void freeThumbprints(Thumbprint *ok);` | — |
| `int okThumbprint(uchar *sha1, Thumbprint *ok);` | — |
| `uchar *readcert(char *filename, int *pcertlen);` | new memory; caller calls `free` |
| `PEMChain*readcertchain(char *filename);` | linked list of `PEMChain`; free each node |
| `void freecertchain(PEMChain *chain);` | — |
| `void pbkdf2_x(uchar *p, ulong plen, uchar *s, ulong slen, ulong rounds, uchar *d, ulong dlen, DigestState* (*x)(uchar*, ulong, uchar*, ulong, uchar*, DigestState*), int xlen);` | — |
| `void hkdfExtract(uchar*, DigestState*(*)(uchar*, ulong, uchar*, DigestState*), int, uchar*, int, uchar*, int);` | — |
| `int hkdfExpand(uchar*, DigestState*(*)(uchar*, ulong, uchar*, DigestState*), int, uchar*, int, uchar*, int, int);` | — |
| `int hkdfKey(uchar*, DigestState*(*x)(uchar*, ulong, uchar*, DigestState*), int xlen, uchar*, int, uchar*, int, uchar*, int, int);` | — |
| `int tsmemcmp(void*, void*, ulong);` | — |

## 9.6 libndb (`<ndb.h>`)

The network database.

**Returns and errors:** Lookups return `nil` when nothing matches. Tuple chains are freed with `ndbfree`, once.

| Signature | Memory |
|---|---|
| `Ndbtuple* csgetval(char*, char*, char*, char*, char*);` | returns the matching tuple chain (`ndbfree`) and copies the value into your buffer |
| `char* csgetvalue(char*, char*, char*, char*, Ndbtuple**);` | new memory; caller calls `free`; the optional tuple out-parameter needs `ndbfree` |
| `Ndbtuple* csipinfo(char*, char*, char*, char**, int);` | tuple chain; release with `ndbfree` |
| `Ndbtuple* dnsquery(char*, char*, char*);` | tuple chain; release with `ndbfree` |
| `char* ipattr(char*);` | pointer into existing data; do not free |
| `Ndb* ndbcat(Ndb*, Ndb*);` | chained database; `ndbclose` |
| `int ndbchanged(Ndb*);` | — |
| `void ndbclose(Ndb*);` | — |
| `Ndbtuple* ndbconcatenate(Ndbtuple*, Ndbtuple*);` | rearranges chains you own; free the result once with `ndbfree` |
| `Ndbtuple* ndbdiscard(Ndbtuple*, Ndbtuple*);` | rearranges chains you own; free the result once with `ndbfree` |
| `void ndbfree(Ndbtuple*);` | — |
| `Ndbtuple* ndbgetipaddr(Ndb*, char*);` | tuple chain; release with `ndbfree` |
| `Ndbtuple* ndbgetval(Ndb*, Ndbs*, char*, char*, char*, char*);` | returns the matching tuple chain (`ndbfree`) and copies the value into your buffer |
| `char* ndbgetvalue(Ndb*, Ndbs*, char*, char*, char*, Ndbtuple**);` | new memory; caller calls `free`; the optional tuple out-parameter needs `ndbfree` |
| `Ndbtuple* ndbfindattr(Ndbtuple*, Ndbtuple*, char*);` | pointer into existing data; do not free |
| `ulong ndbhash(char*, int);` | — |
| `Ndbtuple* ndbipinfo(Ndb*, char*, char*, char**, int);` | tuple chain; release with `ndbfree` |
| `Ndbtuple* ndblookval(Ndbtuple*, Ndbtuple*, char*, char*);` | pointer into existing data; do not free |
| `Ndbtuple* ndbnew(char*, char*);` | tuple chain; release with `ndbfree` |
| `Ndb* ndbopen(char*);` | release with `ndbclose` |
| `Ndbtuple* ndbparse(Ndb*);` | tuple chain; release with `ndbfree` |
| `int ndbreopen(Ndb*);` | — |
| `Ndbtuple* ndbreorder(Ndbtuple*, Ndbtuple*);` | rearranges chains you own; free the result once with `ndbfree` |
| `Ndbtuple* ndbsearch(Ndb*, Ndbs*, char*, char*);` | tuple chain; release with `ndbfree` |
| `void ndbsetval(Ndbtuple*, char*, int);` | — |
| `Ndbtuple* ndbsnext(Ndbs*, char*, char*);` | tuple chain; release with `ndbfree` |
| `Ndbtuple* ndbsubstitute(Ndbtuple*, Ndbtuple*, Ndbtuple*);` | rearranges chains you own; free the result once with `ndbfree` |
| `void ndbsetmalloctag(Ndbtuple*, uintptr);` | — |

## 9.7 libauth (`<auth.h>`)

factotum client, login and name space construction.

**Returns and errors:** Integer functions return -1 on error; `auth_chuid` and `newns` change the calling process.

| Signature | Memory |
|---|---|
| `int newns(char*, char*);` | — |
| `int addns(char*, char*);` | — |
| `int noworld(char*);` | — |
| `int amount(int, char*, int, char*);` | — |
| `int login(char*, char*, char*);` | — |
| `int httpauth(char*, char*);` | — |
| `int _attrfmt(Fmt*);` | — |
| `Attr *_copyattr(Attr*);` | `Attr` list; release with `_freeattr` |
| `Attr *_delattr(Attr*, char*);` | the updated list |
| `Attr *_findattr(Attr*, char*);` | pointer into the list |
| `void _freeattr(Attr*);` | — |
| `Attr *_mkattr(int, char*, char*, Attr*);` | `Attr` list; release with `_freeattr` |
| `Attr *_parseattr(char*);` | `Attr` list; release with `_freeattr` |
| `char *_strfindattr(Attr*, char*);` | pointer into the list |
| `AuthInfo* fauth_proxy(int, AuthRpc *rpc, AuthGetkey *getkey, char *params);` | `AuthInfo`; release with `auth_freeAI`; `nil` on failure |
| `AuthInfo* auth_proxy(int fd, AuthGetkey *getkey, char *fmt, ...);` | `AuthInfo`; release with `auth_freeAI`; `nil` on failure |
| `int auth_getkey(char*);` | — |
| `int (*amount_getkey)(char*);` | — |
| `void auth_freeAI(AuthInfo *ai);` | — |
| `int auth_chuid(AuthInfo *ai, char *ns);` | — |
| `Chalstate *auth_challenge(char*, ...);` | `Chalstate`; release with `auth_freechal` |
| `AuthInfo* auth_response(Chalstate*);` | `AuthInfo`; release with `auth_freeAI`; `nil` on failure |
| `int auth_respond(void*, uint, char*, uint, void*, uint, AuthGetkey *getkey, char*, ...);` | — |
| `void auth_freechal(Chalstate*);` | — |
| `AuthInfo* auth_userpasswd(char *user, char *passwd);` | `AuthInfo`; release with `auth_freeAI`; `nil` on failure |
| `UserPasswd* auth_getuserpasswd(AuthGetkey *getkey, char*, ...);` | `UserPasswd`; wipe the password, then `free` |
| `AuthInfo* auth_getinfo(AuthRpc *rpc);` | `AuthInfo`; release with `auth_freeAI`; `nil` on failure |
| `AuthRpc* auth_allocrpc(int afd);` | release with `auth_freerpc` (does not close the fd) |
| `Attr* auth_attr(AuthRpc *rpc);` | `Attr` list; `_freeattr` |
| `void auth_freerpc(AuthRpc *rpc);` | — |
| `uint auth_rpc(AuthRpc *rpc, char *verb, void *a, int n);` | — |
| `int auth_wep(char*, char*, ...);` | — |

## 9.8 libString (`<String.h>`)

Growable strings.

**Returns and errors:** Use `s_to_c` to read the C string; the pointer is invalid after the `String` changes or is freed.

| Signature | Memory |
|---|---|
| `String* s_append(String*, char*);` | a `String` you must `s_free` once; use the returned pointer |
| `String* s_array(char*, int);` | release with `s_free_array` |
| `String* s_copy(char*);` | `String`; release with `s_free` |
| `void s_free(String*);` | — |
| `String* s_incref(String*);` | adds a reference; each needs `s_free` |
| `String* s_memappend(String*, char*, int);` | a `String` you must `s_free` once; use the returned pointer |
| `String* s_nappend(String*, char*, int);` | a `String` you must `s_free` once; use the returned pointer |
| `String* s_new(void);` | `String`; release with `s_free` |
| `String* s_newalloc(int);` | `String`; release with `s_free` |
| `String* s_parse(String*, String*);` | a `String` you must `s_free` once; use the returned pointer |
| `String* s_reset(String*);` | a `String` you must `s_free` once; use the returned pointer |
| `String* s_restart(String*);` | a `String` you must `s_free` once; use the returned pointer |
| `void s_terminate(String*);` | — |
| `void s_tolower(String*);` | — |
| `void s_putc(String*, int);` | — |
| `String* s_unique(String*);` | a `String` you must `s_free` once; use the returned pointer |
| `String* s_grow(String*, int);` | a `String` you must `s_free` once; use the returned pointer |
| `int s_read(Biobuf*, String*, int);` | — |
| `char *s_read_line(Biobuf*, String*);` | pointer into the destination `String` |
| `char *s_getline(Biobuf*, String*);` | pointer into the destination `String` |
| `char *s_rdinstack(Sinstack*, String*);` | pointer into the destination `String` |
| `Sinstack *s_allocinstack(char*);` | a `String` you must `s_free` once; use the returned pointer |
| `void s_freeinstack(Sinstack*);` | — |

## 9.9 libregexp (`<regexp.h>`)

Regular expressions.

**Returns and errors:** `regexec` returns 1 for a match, 0 for none, negative on error.

| Signature | Memory |
|---|---|
| `Reprog *regcomp(char*);` | `Reprog`; one `free` |
| `Reprog *regcomplit(char*);` | `Reprog`; one `free` |
| `Reprog *regcompnl(char*);` | `Reprog`; one `free` |
| `void regerror(char*);` | — |
| `int regexec(Reprog*, char*, Resub*, int);` | — |
| `void regsub(char*, char*, int, Resub*, int);` | — |
| `int rregexec(Reprog*, Rune*, Resub*, int);` | — |
| `void rregsub(Rune*, Rune*, int, Resub*, int);` | — |

## 9.10 libavl (`<avl.h>`)

AVL trees.

**Returns and errors:** The tree links `Avl` fields embedded in your structures; you allocate and free them.

| Signature | Memory |
|---|---|
| `Avl *avlnext(Avlwalk *walk);` | node owned by the tree/your structures |
| `Avl *avlprev(Avlwalk *walk);` | node owned by the tree/your structures |
| `Avlwalk *avlwalk(Avltree *tree);` | walker; release with `endwalk` |
| `void deleteavl(Avltree *tree, Avl *key, Avl **oldp);` | — |
| `void endwalk(Avlwalk *walk);` | — |
| `void insertavl(Avltree *tree, Avl *new, Avl **oldp);` | — |
| `Avl *lookupavl(Avltree *tree, Avl *key);` | node owned by the tree/your structures |
| `Avltree *mkavltree(int(*cmp)(Avl*, Avl*));` | new memory; caller calls `free` |
| `Avl* searchavl(Avltree *tree, Avl *key, int neighbor);` | node owned by the tree/your structures |

## 9.11 libjson (`<json.h>`)

JSON parsing and printing.

**Returns and errors:** `jsonparse` returns `nil` and sets the error string on bad input.

| Signature | Memory |
|---|---|
| `JSON* jsonparse(char *);` | tree; release with `jsonfree` |
| `void jsonfree(JSON *);` | — |
| `JSON* jsonbyname(JSON *, char *);` | node inside the tree |
| `char* jsonstr(JSON *);` | string inside the node |
| `int JSONfmt(Fmt*);` | — |
| `void JSONfmtinstall(void);` | — |

## 9.12 libmp (`<mp.h>`)

Arbitrary precision integers.

**Returns and errors:** Most operations write into a destination you supply.

| Signature | Memory |
|---|---|
| `void mpsetminbits(int n);` | — |
| `mpint* mpnew(int n);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `void mpfree(mpint *b);` | — |
| `void mpbits(mpint *b, int n);` | — |
| `mpint* mpnorm(mpint *b);` | the same `mpint` |
| `mpint* mpcopy(mpint *b);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `void mpassign(mpint *old, mpint *new);` | — |
| `mpint* mprand(int bits, void (*gen)(uchar*, int), mpint *b);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `mpint* mpnrand(mpint *n, void (*gen)(uchar*, int), mpint *b);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `mpint* strtomp(char*, char**, int, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `int mpfmt(Fmt*);` | — |
| `char* mptoa(mpint*, int, char*, int);` | new memory; caller calls `free` if the buffer argument is `nil` |
| `mpint* letomp(uchar*, uint, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `int mptole(mpint*, uchar*, uint, uchar**);` | — |
| `void mptolel(mpint *b, uchar *p, int n);` | — |
| `mpint* betomp(uchar*, uint, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `int mptobe(mpint*, uchar*, uint, uchar**);` | — |
| `void mptober(mpint *b, uchar *p, int n);` | — |
| `uint mptoui(mpint*);` | — |
| `mpint* uitomp(uint, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `int mptoi(mpint*);` | — |
| `mpint* itomp(int, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `uvlong mptouv(mpint*);` | — |
| `mpint* uvtomp(uvlong, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `vlong mptov(mpint*);` | — |
| `mpint* vtomp(vlong, mpint*);` | `mpint`; `mpfree` (when you pass a destination it is reused) |
| `void mpdigdiv(mpdigit *dividend, mpdigit divisor, mpdigit *quotient);` | — |
| `void mpadd(mpint *b1, mpint *b2, mpint *sum);` | — |
| `void mpsub(mpint *b1, mpint *b2, mpint *diff);` | — |
| `void mpleft(mpint *b, int shift, mpint *res);` | — |
| `void mpright(mpint *b, int shift, mpint *res);` | — |
| `void mpmul(mpint *b1, mpint *b2, mpint *prod);` | — |
| `void mpexp(mpint *b, mpint *e, mpint *m, mpint *res);` | — |
| `void mpmod(mpint *b, mpint *m, mpint *remainder);` | — |
| `void mpmodadd(mpint *b1, mpint *b2, mpint *m, mpint *sum);` | — |
| `void mpmodsub(mpint *b1, mpint *b2, mpint *m, mpint *diff);` | — |
| `void mpmodmul(mpint *b1, mpint *b2, mpint *m, mpint *prod);` | — |
| `void mpdiv(mpint *dividend, mpint *divisor, mpint *quotient, mpint *remainder);` | — |
| `int mpcmp(mpint *b1, mpint *b2);` | — |
| `void mpsel(int s, mpint *b1, mpint *b2, mpint *res);` | — |
| `void mpextendedgcd(mpint *a, mpint *b, mpint *d, mpint *x, mpint *y);` | — |
| `void mpinvert(mpint *b, mpint *m, mpint *res);` | — |
| `int mpsignif(mpint*);` | — |
| `int mplowbits0(mpint*);` | — |
| `void mpvecadd(mpdigit *a, int alen, mpdigit *b, int blen, mpdigit *sum);` | — |
| `void mpvecsub(mpdigit *a, int alen, mpdigit *b, int blen, mpdigit *diff);` | — |
| `void mpvecdigmuladd(mpdigit *b, int n, mpdigit m, mpdigit *p);` | — |
| `int mpvecdigmulsub(mpdigit *b, int n, mpdigit m, mpdigit *p);` | — |
| `void mpvecmul(mpdigit *a, int alen, mpdigit *b, int blen, mpdigit *p);` | — |
| `void mpvectsmul(mpdigit *a, int alen, mpdigit *b, int blen, mpdigit *p);` | — |
| `int mpveccmp(mpdigit *a, int alen, mpdigit *b, int blen);` | — |
| `int mpvectscmp(mpdigit *a, int alen, mpdigit *b, int blen);` | — |
| `void mpdigdiv(mpdigit *dividend, mpdigit divisor, mpdigit *quotient);` | — |
| `int mpmagcmp(mpint *b1, mpint *b2);` | — |
| `void mpmagadd(mpint *b1, mpint *b2, mpint *sum);` | — |
| `void mpmagsub(mpint *b1, mpint *b2, mpint *sum);` | — |
| `CRTpre* crtpre(int, mpint**);` | release with `crtprefree` |
| `CRTres* crtin(CRTpre*, mpint*);` | release with `crtresfree` |
| `void crtout(CRTpre*, CRTres*, mpint*);` | — |
| `void crtprefree(CRTpre*);` | — |
| `void crtresfree(CRTres*);` | — |
| `mpint *mpfield(mpint*);` | field modulus; release with `mpfree` |
| `Mfield *gmfield(mpint*);` | field modulus; release with `mpfree` |
| `Mfield *cnfield(mpint*);` | field modulus; release with `mpfree` |

## 9.13 libflate (`<flate.h>`)

Deflate and zlib compression.

**Returns and errors:** Functions return `FlateOk` (0) or a negative code; `flateerr` gives the text.

| Signature | Memory |
|---|---|
| `int deflateinit(void);` | — |
| `int deflate(void *wr, int (*w)(void*, void*, int), void *rr, int (*r)(void*, void*, int), int level, int debug);` | — |
| `int inflateinit(void);` | — |
| `int inflate(void *wr, int (*w)(void*, void*, int), void *getr, int (*get)(void*));` | — |
| `int inflateblock(uchar *dst, int dsize, uchar *src, int ssize);` | — |
| `int deflateblock(uchar *dst, int dsize, uchar *src, int ssize, int level, int debug);` | — |
| `int deflatezlib(void *wr, int (*w)(void*, void*, int), void *rr, int (*r)(void*, void*, int), int level, int debug);` | — |
| `int inflatezlib(void *wr, int (*w)(void*, void*, int), void *getr, int (*get)(void*));` | — |
| `int inflatezlibblock(uchar *dst, int dsize, uchar *src, int ssize);` | — |
| `int deflatezlibblock(uchar *dst, int dsize, uchar *src, int ssize, int level, int debug);` | — |
| `char *flateerr(int err);` | constant string |
| `ulong *mkcrctab(ulong);` | new memory; caller calls `free` |
| `ulong blockcrc(ulong *tab, ulong crc, void *buf, int n);` | — |
| `ulong adler32(ulong adler, void *buf, int n);` | — |

## 9.14 libdraw (`<draw.h>`)

Graphics.

**Returns and errors:** Release `Image` with `freeimage`, `Font` with `freefont`, `Screen` with `freescreen`.

```c
int Rfmt(Fmt*);
int Pfmt(Fmt*);
char* chantostr(char*, ulong);
ulong strtochan(char*);
int chantodepth(ulong);
int mousescrollsize(int);
Image* _allocimage(Image*, Display*, Rectangle, ulong, int, ulong, int, int);
Image* allocimage(Display*, Rectangle, ulong, int, ulong);
uchar* bufimage(Display*, int);
int bytesperline(Rectangle, int);
void closedisplay(Display*);
void drawerror(Display*, char*);
int flushimage(Display*, int);
int freeimage(Image*);
int _freeimage1(Image*);
int geninitdraw(char*, void(*)(Display*, char*), char*, char*, char*, int);
int initdraw(void(*)(Display*, char*), char*, char*);
int newwindow(char*);
Display* initdisplay(char*, char*, void(*)(Display*, char*));
int loadimage(Image*, Rectangle, uchar*, int);
int cloadimage(Image*, Rectangle, uchar*, int);
int getwindow(Display*, int);
int gengetwindow(Display*, char*, Image**, Screen**, int);
Image* readimage(Display*, int, int);
Image* creadimage(Display*, int, int);
int unloadimage(Image*, Rectangle, uchar*, int);
int wordsperline(Rectangle, int);
int writeimage(int, Image*, int);
Image* namedimage(Display*, char*);
int nameimage(Image*, char*, int);
Image* allocimagemix(Display*, ulong, ulong);
void readcolmap(Display*, RGB*);
void writecolmap(Display*, RGB*);
ulong setalpha(ulong, uchar);
Screen* allocscreen(Image*, Image*, int);
Image* _allocwindow(Image*, Screen*, Rectangle, int, ulong);
Image* allocwindow(Screen*, Rectangle, int, ulong);
void bottomnwindows(Image**, int);
void bottomwindow(Image*);
int freescreen(Screen*);
Screen* publicscreen(Display*, int, ulong);
void topnwindows(Image**, int);
void topwindow(Image*);
int originwindow(Image*, Point, Point);
Point Pt(int, int);
Rectangle Rect(int, int, int, int);
Rectangle Rpt(Point, Point);
Point addpt(Point, Point);
Point subpt(Point, Point);
Point divpt(Point, int);
Point mulpt(Point, int);
int eqpt(Point, Point);
int eqrect(Rectangle, Rectangle);
Rectangle insetrect(Rectangle, int);
Rectangle rectaddpt(Rectangle, Point);
Rectangle rectsubpt(Rectangle, Point);
Rectangle canonrect(Rectangle);
int rectXrect(Rectangle, Rectangle);
int rectinrect(Rectangle, Rectangle);
void combinerect(Rectangle*, Rectangle);
int rectclip(Rectangle*, Rectangle);
int ptinrect(Point, Rectangle);
void replclipr(Image*, int, Rectangle);
int drawreplxy(int, int, int);
Point drawrepl(Rectangle, Point);
int rgb2cmap(int, int, int);
int cmap2rgb(int);
int cmap2rgba(int);
void icossin(int, int*, int*);
void icossin2(int, int, int*, int*);
void draw(Image*, Rectangle, Image*, Image*, Point);
void drawop(Image*, Rectangle, Image*, Image*, Point, Drawop);
void gendraw(Image*, Rectangle, Image*, Point, Image*, Point);
void gendrawop(Image*, Rectangle, Image*, Point, Image*, Point, Drawop);
void line(Image*, Point, Point, int, int, int, Image*, Point);
void lineop(Image*, Point, Point, int, int, int, Image*, Point, Drawop);
void poly(Image*, Point*, int, int, int, int, Image*, Point);
void polyop(Image*, Point*, int, int, int, int, Image*, Point, Drawop);
void fillpoly(Image*, Point*, int, int, Image*, Point);
void fillpolyop(Image*, Point*, int, int, Image*, Point, Drawop);
Point string(Image*, Point, Image*, Point, Font*, char*);
Point stringop(Image*, Point, Image*, Point, Font*, char*, Drawop);
Point stringn(Image*, Point, Image*, Point, Font*, char*, int);
Point stringnop(Image*, Point, Image*, Point, Font*, char*, int, Drawop);
Point runestring(Image*, Point, Image*, Point, Font*, Rune*);
Point runestringop(Image*, Point, Image*, Point, Font*, Rune*, Drawop);
Point runestringn(Image*, Point, Image*, Point, Font*, Rune*, int);
Point runestringnop(Image*, Point, Image*, Point, Font*, Rune*, int, Drawop);
Point stringbg(Image*, Point, Image*, Point, Font*, char*, Image*, Point);
Point stringbgop(Image*, Point, Image*, Point, Font*, char*, Image*, Point, Drawop);
Point stringnbg(Image*, Point, Image*, Point, Font*, char*, int, Image*, Point);
Point stringnbgop(Image*, Point, Image*, Point, Font*, char*, int, Image*, Point, Drawop);
Point runestringbg(Image*, Point, Image*, Point, Font*, Rune*, Image*, Point);
Point runestringbgop(Image*, Point, Image*, Point, Font*, Rune*, Image*, Point, Drawop);
Point runestringnbg(Image*, Point, Image*, Point, Font*, Rune*, int, Image*, Point);
Point runestringnbgop(Image*, Point, Image*, Point, Font*, Rune*, int, Image*, Point, Drawop);
Point _string(Image*, Point, Image*, Point, Font*, char*, Rune*, int, Rectangle, Image*, Point, Drawop);
Point stringsubfont(Image*, Point, Image*, Subfont*, char*);
int bezier(Image*, Point, Point, Point, Point, int, int, int, Image*, Point);
int bezierop(Image*, Point, Point, Point, Point, int, int, int, Image*, Point, Drawop);
int bezspline(Image*, Point*, int, int, int, int, Image*, Point);
int bezsplineop(Image*, Point*, int, int, int, int, Image*, Point, Drawop);
int bezsplinepts(Point*, int, Point**);
int fillbezier(Image*, Point, Point, Point, Point, int, Image*, Point);
int fillbezierop(Image*, Point, Point, Point, Point, int, Image*, Point, Drawop);
int fillbezspline(Image*, Point*, int, int, Image*, Point);
int fillbezsplineop(Image*, Point*, int, int, Image*, Point, Drawop);
void ellipse(Image*, Point, int, int, int, Image*, Point);
void ellipseop(Image*, Point, int, int, int, Image*, Point, Drawop);
void fillellipse(Image*, Point, int, int, Image*, Point);
void fillellipseop(Image*, Point, int, int, Image*, Point, Drawop);
void arc(Image*, Point, int, int, int, Image*, Point, int, int);
void arcop(Image*, Point, int, int, int, Image*, Point, int, int, Drawop);
void fillarc(Image*, Point, int, int, Image*, Point, int, int);
void fillarcop(Image*, Point, int, int, Image*, Point, int, int, Drawop);
void border(Image*, Rectangle, int, Image*, Point);
void borderop(Image*, Rectangle, int, Image*, Point, Drawop);
Font* openfont(Display*, char*);
Font* buildfont(Display*, char*, char*);
void freefont(Font*);
Font* mkfont(Subfont*, Rune);
int cachechars(Font*, char**, Rune**, ushort*, int, int*, char**);
void agefont(Font*);
Subfont* allocsubfont(char*, int, int, int, Fontchar*, Image*);
Subfont* lookupsubfont(Display*, char*);
void installsubfont(char*, Subfont*);
void uninstallsubfont(Subfont*);
void freesubfont(Subfont*);
Subfont* readsubfont(Display*, char*, int, int);
Subfont* readsubfonti(Display*, char*, int, Image*, int);
int writesubfont(int, Subfont*);
void _unpackinfo(Fontchar*, uchar*, int);
Point stringsize(Font*, char*);
int stringwidth(Font*, char*);
int stringnwidth(Font*, char*, int);
Point runestringsize(Font*, Rune*);
int runestringwidth(Font*, Rune*);
int runestringnwidth(Font*, Rune*, int);
Point strsubfontwidth(Subfont*, char*);
int loadchar(Font*, Rune, Cacheinfo*, int, int, char**);
char* subfontname(char*, char*, int);
Subfont* _getsubfont(Display*, char*);
Subfont* getdefont(Display*);
void lockdisplay(Display*);
void unlockdisplay(Display*);
int drawlsetrefresh(ulong, int, void*, void*);
void _setdrawop(Display*, Drawop);
void _twiddlecompressed(uchar*, int);
int _compblocksize(Rectangle, int);
void drawsetdebug(int);
```

## 9.15 libmemdraw (`<memdraw.h>`)

In-memory graphics.

**Returns and errors:** Release `Memimage` with `freememimage`.

```c
Memimage* allocmemimage(Rectangle, ulong);
Memimage* allocmemimaged(Rectangle, ulong, Memdata*);
Memimage* readmemimage(int);
Memimage* creadmemimage(int);
int writememimage(int, Memimage*);
void freememimage(Memimage*);
int loadmemimage(Memimage*, Rectangle, uchar*, int);
int cloadmemimage(Memimage*, Rectangle, uchar*, int);
int unloadmemimage(Memimage*, Rectangle, uchar*, int);
ulong* wordaddr(Memimage*, Point);
uchar* byteaddr(Memimage*, Point);
int drawclip(Memimage*, Rectangle*, Memimage*, Point*, Memimage*, Point*, Rectangle*, Rectangle*);
void memfillcolor(Memimage*, ulong);
int memsetchan(Memimage*, ulong);
void memdraw(Memimage*, Rectangle, Memimage*, Point, Memimage*, Point, int);
void memline(Memimage*, Point, Point, int, int, int, Memimage*, Point, int);
void mempoly(Memimage*, Point*, int, int, int, int, Memimage*, Point, int);
void memfillpoly(Memimage*, Point*, int, int, Memimage*, Point, int);
void _memfillpolysc(Memimage*, Point*, int, int, Memimage*, Point, int, int, int, int);
void memimagedraw(Memimage*, Rectangle, Memimage*, Point, Memimage*, Point, int);
int hwdraw(Memdrawparam*);
void memimageline(Memimage*, Point, Point, int, int, int, Memimage*, Point, int);
void _memimageline(Memimage*, Point, Point, int, int, int, Memimage*, Point, Rectangle, int);
Point memimagestring(Memimage*, Point, Memimage*, Point, Memsubfont*, char*);
void memellipse(Memimage*, Point, int, int, int, Memimage*, Point, int);
void memarc(Memimage*, Point, int, int, int, Memimage*, Point, int, int, int);
Rectangle memlinebbox(Point, Point, int, int, int);
int memlineendsize(int);
void _memmkcmap(void);
void memimageinit(void);
Memsubfont* allocmemsubfont(char*, int, int, int, Fontchar*, Memimage*);
Memsubfont* openmemsubfont(char*);
void freememsubfont(Memsubfont*);
Point memsubfontwidth(Memsubfont*, char*);
Memsubfont* getmemdefont(void);
void memimagemove(void*, void*);
void memdrawallocinit(void);
void rdb(void);
int iprint(char*, ...);
```

## 9.16 libmemlayer (`<memlayer.h>`)

Layered windows.

**Returns and errors:** Release layers with `memldelete`.

```c
int memload(Memimage*, Rectangle, uchar*, int, int);
int memunload(Memimage*, Rectangle, uchar*, int);
void _memlayerop(void (*fn)(Memimage*, Rectangle, Rectangle, void*, int), Memimage*, Rectangle, Rectangle, void*);
Memimage* memlalloc(Memscreen*, Rectangle, Refreshfn, void*, ulong);
void memldelete(Memimage*);
void memlfree(Memimage*);
void memltofront(Memimage*);
void memltofrontn(Memimage**, int);
void _memltofrontfill(Memimage*, int);
void memltorear(Memimage*);
void memltorearn(Memimage**, int);
int memlsetrefresh(Memimage*, Refreshfn, void*);
void memlhide(Memimage*, Rectangle);
void memlexpose(Memimage*, Rectangle);
void _memlsetclear(Memscreen*);
int memlorigin(Memimage*, Point, Point);
void memlnorefresh(Memimage*, Rectangle, void*);
```

## 9.17 libmach (`<mach.h>`)

Object files and debugging.

**Returns and errors:** Used by debuggers and profilers; see `sys/src/libmach` for ownership.

```c
Map* attachproc(int, int, int, Fhdr*);
int beieee80ftos(char*, int, void*);
int beieeesftos(char*, int, void*);
int beieeedftos(char*, int, void*);
ushort beswab(ushort);
ulong beswal(ulong);
uvlong beswav(uvlong);
uvlong ciscframe(Map*, uvlong, uvlong, uvlong, uvlong);
int cisctrace(Map*, uvlong, uvlong, uvlong, Tracer);
int crackhdr(int fd, Fhdr*);
uvlong file2pc(char*, long);
int fileelem(Sym**, uchar *, char*, int);
long fileline(char*, int, uvlong);
int filesym(int, char*, int);
int findlocal(Symbol*, char*, Symbol*);
int findseg(Map*, char*);
int findsym(uvlong, int, Symbol *);
int fnbound(uvlong, uvlong*);
int fpformat(Map*, Reglist*, char*, int, int);
int get1(Map*, uvlong, uchar*, int);
int get2(Map*, uvlong, ushort*);
int get4(Map*, uvlong, ulong*);
int get8(Map*, uvlong, uvlong*);
int geta(Map*, uvlong, uvlong*);
int getauto(Symbol*, int, int, Symbol*);
Sym* getsym(int);
int globalsym(Symbol *, int);
char* _hexify(char*, ulong, int);
int ieeesftos(char*, int, ulong);
int ieeedftos(char*, int, ulong, ulong);
int isar(Biobuf*);
int leieee80ftos(char*, int, void*);
int leieeesftos(char*, int, void*);
int leieeedftos(char*, int, void*);
ushort leswab(ushort);
ulong leswal(ulong);
uvlong leswav(uvlong);
uvlong line2addr(long, uvlong, uvlong);
Map* loadmap(Map*, int, Fhdr*);
int localaddr(Map*, char*, char*, uvlong*, Rgetter);
int localsym(Symbol*, int);
int lookup(char*, char*, Symbol*);
void machbytype(int);
int machbyname(char*);
int nextar(Biobuf*, int, char*);
Map* newmap(Map*, int);
void objtraverse(void(*)(Sym*, void*), void*);
int objtype(Biobuf*, char**);
uvlong pc2sp(uvlong);
long pc2line(uvlong);
int put1(Map*, uvlong, uchar*, int);
int put2(Map*, uvlong, ushort);
int put4(Map*, uvlong, ulong);
int put8(Map*, uvlong, uvlong);
int puta(Map*, uvlong, uvlong);
int readar(Biobuf*, int, vlong, int);
int readobj(Biobuf*, int);
uvlong riscframe(Map*, uvlong, uvlong, uvlong, uvlong);
int risctrace(Map*, uvlong, uvlong, uvlong, Tracer);
int setmap(Map*, int, uvlong, uvlong, vlong, char*);
Sym* symbase(long*);
int syminit(int, Fhdr*);
int symoff(char*, int, uvlong, int);
void textseg(uvlong, Fhdr*);
int textsym(Symbol*, int);
void unusemap(Map*, int);
```

## 9.18 libventi (`<venti.h>`)

venti client and server.

**Returns and errors:** `Packet` is released with `packetfree`; connections with `vtfreeconn`. Calls return -1 or `nil` on error.

```c
Packet* packetalloc(void);
void packetappend(Packet*, uchar *buf, int n);
uint packetasize(Packet*);
int packetcmp(Packet*, Packet*);
int packetcompact(Packet*);
void packetconcat(Packet*, Packet*);
int packetconsume(Packet*, uchar *buf, int n);
int packetcopy(Packet*, uchar *buf, int offset, int n);
Packet* packetdup(Packet*, int offset, int n);
Packet* packetforeign(uchar *buf, int n, void (*free)(void *a), void *a);
int packetfragments(Packet*, IOchunk*, int nio, int offset);
void packetfree(Packet*);
uchar* packetheader(Packet*, int n);
uchar* packetpeek(Packet*, uchar *buf, int offset, int n);
void packetprefix(Packet*, uchar *buf, int n);
void packetsha1(Packet*, uchar sha1[20]);
uint packetsize(Packet*);
Packet* packetsplit(Packet*, int n);
void packetstats(void);
uchar* packettrailer(Packet*, int n);
int packettrim(Packet*, int offset, int n);
VtLog* vtlogopen(char *name, uint size);
void vtlogprint(VtLog *log, char *fmt, ...);
void vtlog(char *name, char *fmt, ...);
void vtlogclose(VtLog*);
void vtlogremove(char *name);
char** vtlognames(int*);
void vtlogdump(int fd, VtLog*);
int vtputstring(Packet*, char*);
int vtgetstring(Packet*, char**);
uint vttodisktype(uint);
uint vtfromdisktype(uint);
void vtentrypack(VtEntry*, uchar*, int index);
int vtentryunpack(VtEntry*, uchar*, int index);
void vtrootpack(VtRoot*, uchar*);
int vtrootunpack(VtRoot*, uchar*);
void vtzeroextend(int type, uchar *buf, uint n, uint nn);
uint vtzerotruncate(int type, uchar *buf, uint n);
int vtparsescore(char *s, char **prefix, uchar score[VtScoreSize]);
int vtscorefmt(Fmt*);
void vtfree(void *);
void* vtmalloc(uintptr);
void* vtmallocz(uintptr);
void* vtrealloc(void *p, uintptr);
void* vtbrk(int n);
char* vtstrdup(char *);
Packet* vtfcallpack(VtFcall*);
int vtfcallunpack(VtFcall*, Packet*);
void vtfcallclear(VtFcall*);
int vtfcallfmt(Fmt*);
VtConn* vtconn(int infd, int outfd);
int vtreconn(VtConn*, int, int);
VtConn* vtdial(char*);
int vtredial(VtConn*, char*);
void vtfreeconn(VtConn*);
int vtsend(VtConn*, Packet*);
Packet* vtrecv(VtConn*);
int vtversion(VtConn* z);
void vtdebug(VtConn* z, char*, ...);
void vthangup(VtConn* z);
int vtgoodbye(VtConn* z);
Packet* vtrpc(VtConn*, Packet*);
Packet* _vtrpc(VtConn*, Packet*, VtFcall*);
void vtrecvproc(void*);
void vtsendproc(void*);
int vtconnect(VtConn*);
int vthello(VtConn*);
int vtread(VtConn*, uchar score[VtScoreSize], uint type, uchar *buf, int n);
int vtwrite(VtConn*, uchar score[VtScoreSize], uint type, uchar *buf, int n);
Packet* vtreadpacket(VtConn*, uchar score[VtScoreSize], uint type, int n);
int vtwritepacket(VtConn*, uchar score[VtScoreSize], uint type, Packet *p);
int vtsync(VtConn*);
int vtping(VtConn*);
void vtsha1(uchar score[VtScoreSize], uchar*, int);
int vtsha1check(uchar score[VtScoreSize], uchar*, int);
u32int vtglobaltolocal(uchar score[VtScoreSize]);
void vtlocaltoglobal(u32int, uchar score[VtScoreSize]);
VtCache*vtcachealloc(VtConn*, int blocksize, ulong nblocks);
void vtcachefree(VtCache*);
VtBlock*vtcachelocal(VtCache*, u32int addr, int type);
VtBlock*vtcacheglobal(VtCache*, uchar score[VtScoreSize], int type);
VtBlock*vtcacheallocblock(VtCache*, int type);
void vtcachesetwrite(VtCache*, int(*)(VtConn*, uchar score[VtScoreSize], uint, uchar*, int));
void vtblockput(VtBlock*);
u32int vtcacheblocksize(VtCache*);
int vtblockwrite(VtBlock*);
VtBlock*vtblockcopy(VtBlock*);
void vtblockduplock(VtBlock*);
VtBlock*vtfileblock(VtFile*, u32int, int mode);
int vtfileblockscore(VtFile*, u32int, uchar score[VtScoreSize]);
void vtfileclose(VtFile*);
VtFile* _vtfilecreate(VtFile*, int offset, int psize, int dsize, int dir);
VtFile* vtfilecreate(VtFile*, int psize, int dsize, int dir);
VtFile* vtfilecreateroot(VtCache*, int psize, int dsize, int type);
int vtfileflush(VtFile*);
int vtfileflushbefore(VtFile*, u64int);
u32int vtfilegetdirsize(VtFile*);
int vtfilegetentry(VtFile*, VtEntry*);
uvlong vtfilegetsize(VtFile*);
void vtfileincref(VtFile*);
int vtfilelock2(VtFile*, VtFile*, int);
int vtfilelock(VtFile*, int);
VtFile* vtfileopen(VtFile*, u32int, int);
VtFile* vtfileopenroot(VtCache*, VtEntry*);
long vtfileread(VtFile*, void*, long, vlong);
int vtfileremove(VtFile*);
int vtfilesetdirsize(VtFile*, u32int);
int vtfilesetentry(VtFile*, VtEntry*);
int vtfilesetsize(VtFile*, u64int);
int vtfiletruncate(VtFile*);
void vtfileunlock(VtFile*);
long vtfilewrite(VtFile*, void*, long, vlong);
int vttimefmt(Fmt*);
```

## 9.19 libhttpd (`<httpd.h>`)

Helpers for httpd.

**Returns and errors:** Most memory comes from the connection’s `Hio`/arena and is released with the request.

```c
void *halloc(HConnect *c, ulong size);
Hio *hbodypush(Hio *hh, ulong len, HFields *te);
int hbuflen(Hio *h, void *p);
int hcheckcontent(HContent*, HContent*, char*, int);
void hclose(Hio*);
ulong hdate2sec(char*);
int hdatefmt(Fmt*);
int hfail(HConnect*, int, ...);
int hflush(Hio*);
int hgetc(Hio*);
int hgethead(HConnect *c, int many);
int hinit(Hio*, int, int);
int hiserror(Hio *h);
int hlflush(Hio*);
int hload(Hio*, char*);
char *hlower(char*);
HContent *hmkcontent(HConnect *c, char *generic, char *specific, HContent *next);
HFields *hmkhfields(HConnect *c, char *s, HSPairs *p, HFields *next);
char *hmkmimeboundary(HConnect *c);
HSPairs *hmkspairs(HConnect *c, char *s, char *t, HSPairs *next);
int hmoved(HConnect *c, char *uri);
void hokheaders(HConnect *c);
int hparseheaders(HConnect*, int timeout);
HSPairs *hparsequery(HConnect *c, char *search);
int hparsereq(HConnect *c, int timeout);
int hparseuri(HConnect*, char*);
int hprint(Hio*, char*, ...);
int hputc(Hio*, int);
void *hreadbuf(Hio *h, void *vsave);
int hredirected(HConnect *c, char *how, char *uri);
void hreqcleanup(HConnect *c);
HFields *hrevhfields(HFields *hf);
HSPairs *hrevspairs(HSPairs *sp);
char *hstrdup(HConnect *c, char *s);
int http11(HConnect*);
int httpfmt(Fmt*);
char *httpunesc(HConnect *c, char *s);
int hunallowed(HConnect *, char *allowed);
int hungetc(Hio *h);
char *hunload(Hio*);
int hurlfmt(Fmt*);
char *hurlunesc(HConnect *c, char *s);
int hwrite(Hio*, void*, int);
int hxferenc(Hio*, int);
```

## 9.20 libip (`<ip.h>`)

IP addresses and interfaces.

**Returns and errors:** `readipifc` returns a list it reuses when you pass it back in.

```c
uchar* defmask(uchar*);
void maskip(uchar*, uchar*, uchar*);
int eipfmt(Fmt*);
int isv4(uchar*);
vlong parseip(uchar*, char*);
vlong parseipmask(uchar*, char*);
char* v4parseip(uchar*, char*);
char* v4parsecidr(uchar*, uchar*, char*);
int parseether(uchar*, char*);
int myipaddr(uchar*, char*);
int myetheraddr(uchar*, char*);
int equivip4(uchar*, uchar*);
int equivip6(uchar*, uchar*);
Ipifc* readipifc(char*, Ipifc*, int);
void hnputv(void*, uvlong);
void hnputl(void*, uint);
void hnputs(void*, ushort);
uvlong nhgetv(void*);
uint nhgetl(void*);
ushort nhgets(void*);
ushort ptclbsum(uchar*, int);
int v6tov4(uchar*, uchar*);
void v4tov6(uchar*, uchar*);
```

## 9.21 libbin (`<bin.h>`)

Arena allocator.

**Returns and errors:** `binfree` releases everything allocated from a `Bin`.

```c
void *binalloc(Bin **, uintptr size, int zero);
void *bingrow(Bin **, void *op, uintptr osize, uintptr size, int zero);
void binfree(Bin **);
```

## 9.22 libdisk (`<disk.h>`)

Disk geometry and prototypes.

**Returns and errors:** `opendisk` returns a structure for the open device.

```c
char* scsierror(int, int);
int scsicmd(Scsi*, uchar*, int, void*, int, int);
int scsi(Scsi*, uchar*, int, void*, int, int);
Scsi* openscsi(char*);
void closescsi(Scsi*);
int scsiready(Scsi*);
Disk* opendisk(char*, int, int);
int rdproto(char*, char*, Protoenum*, Protowarn*, void*);
```

## 9.23 libdraw (`<mouse.h>`)

Mouse.

**Returns and errors:** `closemouse` releases what `initmouse` returns.

```c
Mousectl* initmouse(char*, Image*);
void moveto(Mousectl*, Point);
int readmouse(Mousectl*);
void closemouse(Mousectl*);
void setcursor(Mousectl*, Cursor*);
void drawgetrect(Rectangle, int);
Rectangle getrect(int, Mousectl*);
int menuhit(int, Mousectl*, Menu*, Screen*);
```

## 9.24 libdraw (`<keyboard.h>`)

Keyboard.

**Returns and errors:** `closekeyboard` releases what `initkeyboard` returns.

```c
Keyboardctl* initkeyboard(char*);
int ctlkeyboard(Keyboardctl*, char*);
void closekeyboard(Keyboardctl*);
```

## 9.25 libdraw (`<event.h>`)

Single-process event library.

**Returns and errors:** Messages are delivered into your `Event`.

```c
void einit(ulong);
ulong estart(ulong, int, int);
ulong estartfn(ulong, int, int, int (*fn)(int, Event*, uchar*, int));
ulong etimer(ulong, int);
ulong event(Event*);
ulong eread(ulong, Event*);
Mouse emouse(void);
int ekbd(void);
int ecanread(ulong);
int ecanmouse(void);
int ecankbd(void);
void eresized(int);
int emenuhit(int, Mouse*, Menu*);
int eatomouse(Mouse*, char*, int);
Rectangle getrect(int, Mouse*);
void esetcursor(Cursor*);
void emoveto(Point);
Rectangle egetrect(int, Mouse*);
void edrawgetrect(Rectangle, int);
int ereadmouse(Mouse*);
int eatomouse(Mouse*, char*, int);
```

## 9.26 libauthsrv (`<authsrv.h>`)

Authentication protocol formats and keys.

**Returns and errors:** Conversion functions work on caller buffers.

```c
int convT2M(Ticket*, char*, char*);
void convM2T(char*, Ticket*, char*);
void convM2Tnoenc(char*, Ticket*);
int convA2M(Authenticator*, char*, char*);
void convM2A(char*, Authenticator*, char*);
int convTR2M(Ticketreq*, char*);
void convM2TR(char*, Ticketreq*);
int convPR2M(Passwordreq*, char*, char*);
void convM2PR(char*, Passwordreq*, char*);
int opasstokey(char*, char*);
int passtokey(char*, char*);
uchar nvcsum(void*, int);
int readnvram(Nvrsafe*, int);
int authdial(char *netroot, char *authdom);
int _asgetticket(int, char*, char*);
int _asrdresp(int, char*, int);
int sslnegotiate(int, Ticket*, char**, char**);
int srvsslnegotiate(int, Ticket*, char**, char**);
```

## 9.27 libc (`<fcall.h>`)

9P marshalling.

**Returns and errors:** `convM2S` leaves strings pointing into the input buffer: keep the buffer while you use the `Fcall`.

```c
uint convM2S(uchar*, uint, Fcall*);
uint convS2M(Fcall*, uchar*, uint);
uint sizeS2M(Fcall*);
int statcheck(uchar *abuf, uint nbuf);
uint convM2D(uchar*, uint, Dir*, char*);
uint convD2M(Dir*, uchar*, uint);
uint sizeD2M(Dir*);
int fcallfmt(Fmt*);
int dirfmt(Fmt*);
int dirmodefmt(Fmt*);
int read9pmsg(int, void*, uint);
```

## 9.28 libc (`<pool.h>`)

The allocator behind `malloc`.

**Returns and errors:** Internal.

```c
void* poolalloc(Pool*, uintptr);
void* poolallocalign(Pool*, uintptr, uintptr, vlong, uintptr);
void poolfree(Pool*, void*);
uintptr poolmsize(Pool*, void*);
void* poolrealloc(Pool*, void*, uintptr);
void poolcheck(Pool*);
int poolcompact(Pool*);
void poolblockcheck(Pool*, void*);
```

## 9.29 libsunrpc (`<sunrpc.h>`)

Sun RPC.

**Returns and errors:** See `sys/src/libsunrpc`.

```c
void sunErrstr(SunStatus);
void sunRpcPrint(Fmt*, SunRpc*);
uint sunRpcSize(SunRpc*);
SunStatus sunRpcPack(uchar*, uchar*, uchar**, SunRpc*);
SunStatus sunRpcUnpack(uchar*, uchar*, uchar**, SunRpc*);
void sunAuthInfoPrint(Fmt*, SunAuthInfo*);
uint sunAuthInfoSize(SunAuthInfo*);
int sunAuthInfoPack(uchar*, uchar*, uchar**, SunAuthInfo*);
int sunAuthInfoUnpack(uchar*, uchar*, uchar**, SunAuthInfo*);
void sunAuthUnixPrint(Fmt*, SunAuthUnix*);
uint sunAuthUnixSize(SunAuthUnix*);
int sunAuthUnixPack(uchar*, uchar*, uchar**, SunAuthUnix*);
int sunAuthUnixUnpack(uchar*, uchar*, uchar**, SunAuthUnix*);
int sunEnumPack(uchar*, uchar*, uchar**, int*);
int sunEnumUnpack(uchar*, uchar*, uchar**, int*);
int sunUint1Pack(uchar*, uchar*, uchar**, u1int*);
int sunUint1Unpack(uchar*, uchar*, uchar**, u1int*);
int sunStringPack(uchar*, uchar*, uchar**, char**, u32int);
int sunStringUnpack(uchar*, uchar*, uchar**, char**, u32int);
uint sunStringSize(char*);
int sunUint32Pack(uchar*, uchar*, uchar**, u32int*);
int sunUint32Unpack(uchar*, uchar*, uchar**, u32int*);
int sunUint64Pack(uchar*, uchar*, uchar**, u64int*);
int sunUint64Unpack(uchar*, uchar*, uchar**, u64int*);
int sunVarOpaquePack(uchar*, uchar*, uchar**, uchar**, u32int*, u32int);
int sunVarOpaqueUnpack(uchar*, uchar*, uchar**, uchar**, u32int*, u32int);
uint sunVarOpaqueSize(u32int);
int sunFixedOpaquePack(uchar*, uchar*, uchar**, uchar*, u32int);
int sunFixedOpaqueUnpack(uchar*, uchar*, uchar**, uchar*, u32int);
uint sunFixedOpaqueSize(u32int);
SunStatus sunCallPack(SunProg*, uchar*, uchar*, uchar**, SunCall*);
SunStatus sunCallUnpack(SunProg*, uchar*, uchar*, uchar**, SunCall*);
SunStatus sunCallUnpackAlloc(SunProg*, SunCallType, uchar*, uchar*, uchar**, SunCall**);
uint sunCallSize(SunProg*, SunCall*);
void sunCallSetup(SunCall*, SunProg*, uint);
int sunRpcFmt(Fmt*);
int sunCallFmt(Fmt*);
void sunFmtInstall(SunProg*);
SunSrv *sunSrv(void);
void sunSrvProg(SunSrv *srv, SunProg *prog, Channel *c);
int sunSrvAnnounce(SunSrv *srv, char *address);
int sunSrvUdp(SunSrv *srv, char *address);
int sunSrvNet(SunSrv *srv, char *address);
int sunSrvFd(SunSrv *srv, int fd);
void sunSrvThreadCreate(SunSrv *srv, void (*fn)(void*), void*);
void sunSrvClose(SunSrv*);
int sunMsgReply(SunMsg*, SunCall*);
int sunMsgDrop(SunMsg*);
int sunMsgReplyError(SunMsg*, SunStatus);
SunClient *sunDial(char*);
int sunClientRpc(SunClient*, ulong, SunCall*, SunCall*, uchar**);
void sunClientClose(SunClient*);
void sunClientFlushRpc(SunClient*, ulong);
void sunClientProg(SunClient*, SunProg*);
void *emalloc(ulong);
void *erealloc(void*, ulong);
```

## 9.30 libsunrpc (`<nfs3.h>`)

NFSv3 messages.

**Returns and errors:** See `sys/src/libsunrpc`.

```c
uint nfsMount3ExportGroupSize(uchar*);
uint nfsMount3ExportSize(NfsMount3Export*);
int nfsMount3ExportPack(uchar*, uchar*, uchar**, NfsMount3Export*);
int nfsMount3ExportUnpack(uchar*, uchar*, uchar**, char**, char***, NfsMount3Export*);
int nfsMount3EntryPack(uchar*, uchar*, uchar**, NfsMount3Entry*);
int nfsMount3EntryUnpack(uchar*, uchar*, uchar**, NfsMount3Entry*);
uint nfsMount3EntrySize(NfsMount3Entry*);
void nfs3Errstr(Nfs3Status);
char *nfs3StatusStr(Nfs3Status);
char *nfs3TypeStr(Nfs3CallType);
char *nfs3SetTimeStr(Nfs3SetTime);
char *nfs3SyncStr(Nfs3Sync);
void nfs3HandlePrint(Fmt*, Nfs3Handle*);
u32int nfs3HandleSize(Nfs3Handle*);
int nfs3HandlePack(uchar*, uchar*, uchar**, Nfs3Handle*);
int nfs3HandleUnpack(uchar*, uchar*, uchar**, Nfs3Handle*);
void nfs3TimePrint(Fmt*, Nfs3Time*);
u32int nfs3TimeSize(Nfs3Time*);
int nfs3TimePack(uchar*, uchar*, uchar**, Nfs3Time*);
int nfs3TimeUnpack(uchar*, uchar*, uchar**, Nfs3Time*);
void nfs3AttrPrint(Fmt*, Nfs3Attr*);
u32int nfs3AttrSize(Nfs3Attr*);
int nfs3AttrPack(uchar*, uchar*, uchar**, Nfs3Attr*);
int nfs3AttrUnpack(uchar*, uchar*, uchar**, Nfs3Attr*);
void nfs3WccAttrPrint(Fmt*, Nfs3WccAttr*);
u32int nfs3WccAttrSize(Nfs3WccAttr*);
int nfs3WccAttrPack(uchar*, uchar*, uchar**, Nfs3WccAttr*);
int nfs3WccAttrUnpack(uchar*, uchar*, uchar**, Nfs3WccAttr*);
void nfs3WccPrint(Fmt*, Nfs3Wcc*);
u32int nfs3WccSize(Nfs3Wcc*);
int nfs3WccPack(uchar*, uchar*, uchar**, Nfs3Wcc*);
int nfs3WccUnpack(uchar*, uchar*, uchar**, Nfs3Wcc*);
void nfs3SetAttrPrint(Fmt*, Nfs3SetAttr*);
u32int nfs3SetAttrSize(Nfs3SetAttr*);
int nfs3SetAttrPack(uchar*, uchar*, uchar**, Nfs3SetAttr*);
int nfs3SetAttrUnpack(uchar*, uchar*, uchar**, Nfs3SetAttr*);
void nfs3EntryPrint(Fmt*, Nfs3Entry*);
u32int nfs3EntrySize(Nfs3Entry*);
int nfs3EntryPack(uchar*, uchar*, uchar**, Nfs3Entry*);
int nfs3EntryUnpack(uchar*, uchar*, uchar**, Nfs3Entry*);
void nfs3EntryPlusPrint(Fmt*, Nfs3Entry*);
u32int nfs3EntryPlusSize(Nfs3Entry*);
int nfs3EntryPlusPack(uchar*, uchar*, uchar**, Nfs3Entry*);
int nfs3EntryPlusUnpack(uchar*, uchar*, uchar**, Nfs3Entry*);
```

## 9.31 libstdio (`<stdio.h>`)

ANSI stdio for ported code.

**Returns and errors:** Follows ISO C; `fclose` releases a `FILE`. Prefer `print` and libbio in new code.

```c
int _IO_getc(FILE *f);
int _IO_putc(int, FILE *);
void clearerr(FILE *);
int fclose(FILE *);
FILE *fdopen(const int, const char *);
int feof(FILE *);
int ferror(FILE *);
int fflush(FILE *);
int fgetc(FILE *);
int fgetpos(FILE *, fpos_t *);
char *fgets(char *, int, FILE *);
int fileno(FILE *);
FILE *fopen(const char *, const char *);
int fprintf(FILE *, const char *, ...);
int fputc(int, FILE *);
int fputs(const char *, FILE *);
long fread(void *, long, long, FILE *);
FILE *freopen(const char *, const char *, FILE *);
int fscanf(FILE *, const char *, ...);
int fseek(FILE *, long, int);
int fseeko(FILE *, long long, int);
int fsetpos(FILE *, const fpos_t *);
long ftell(FILE *);
long long ftello(FILE *);
long fwrite(const void *, long, long, FILE *);
int getc(FILE *);
int getchar(void);
char *gets(char *);
void perror(const char *);
int printf(const char *, ...);
int putc(int, FILE *);
int putchar(int);
int puts(const char *);
void rewind(FILE *);
int scanf(const char *, ...);
char *sclose(FILE *);
void setbuf(FILE *, void *);
int setvbuf(FILE *, void *, int, long);
int snprintf(char *, int, const char *, ...);
FILE *sopenr(const char *);
FILE *sopenw(void);
int sprintf(char *, const char *, ...);
int sscanf(const char *, const char *, ...);
FILE *tmpfile(void);
char *tmpnam(char *);
int ungetc(int, FILE *);
int vfprintf(FILE *, const char *, va_list);
int vfscanf(FILE *, const char *, va_list);
int vprintf(const char *, va_list);
int vsnprintf(char *, int, const char *, va_list);
int vsprintf(char *, const char *, va_list);
```
