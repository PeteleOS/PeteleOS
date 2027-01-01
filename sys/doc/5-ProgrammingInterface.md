# 5. Programming Interface

Include order: `<u.h>` (machine types), `<libc.h>`, then other headers. Headers name their library with `#pragma lib`, so you normally pass no `-l` options.

## 5.1 System calls

Numbers: `sys/src/libc/9syscall/sys.h`. Kernel: `sys/src/9k/port/sysfile.c`, `sysproc.c`, `sysseg.c`, `sysauth.c`.

### Files and descriptors
| Call | Notes |
|---|---|
| `int open(char *file, int mode)` | `OREAD`, `OWRITE`, `ORDWR`, `OEXEC`; or `OTRUNC`, `OCEXEC`, `ORCLOSE` |
| `int create(char *file, int mode, ulong perm)` | truncates if it exists, unless `OEXCL`; `DMDIR` makes a directory |
| `int close(int fd)` | |
| `long pread/pwrite(int fd, void *buf, long n, vlong off)` | offset -1 means the current position |
| `long read/write(int fd, void *buf, long n)` | library wrappers; may transfer less than asked |
| `long readn(int fd, void *buf, long n)` | loop until `n` bytes or EOF |
| `vlong seek(int fd, vlong off, int type)` | 0 start, 1 current, 2 end |
| `int dup(int old, int new)` | `new = -1` picks the lowest free |
| `int pipe(int fd[2])` | |
| `int remove(char *file)` | |
| `int fd2path(int fd, char *buf, int n)` | name of an open file |

### Metadata
`dirstat`, `dirfstat`, `dirwstat`, `dirfwstat`, `dirread`, `dirreadall` work with `Dir`; the raw calls are `stat`, `fstat`, `wstat`, `fwstat`. Initialise with `nulldir(&d)` before `dirwstat` so that only the fields you set change. `access(name, AEXIST|AREAD|AWRITE|AEXEC)` checks permissions.

### Name space
`bind`, `mount`, `unmount`, `chdir`, `fauth`, `fversion`.

### Processes and time
`rfork`, `exec`, `exits`, `await`, `sleep(ms)` (`sleep(0)` yields), `alarm(ms)` (posts note `alarm`), `rendezvous`, `notify`, `noted`, `nsec`.

### Memory
`brk_` (use `malloc` instead), `segattach`, `segdetach`, `segfree`, `segflush`, `segbrk`. `segattach(0, "shared", nil, len)` creates memory shared with children.

### Synchronisation and errors
`semacquire`, `tsemacquire`, `semrelease`, `errstr`.

### Permissions
Modes are Unix-like `rwxrwxrwx` for owner, group and others. New files inherit restrictions from their directory: `create` masks the requested permissions with those of the parent.

### Idiomatic file copy
```c
#include <u.h>
#include <libc.h>

static void
copy(int in, char *name)
{
	char buf[8192];
	long n;

	while((n = read(in, buf, sizeof buf)) > 0)
		if(write(1, buf, n) != n)
			sysfatal("write: %r");
	if(n < 0)
		sysfatal("read %s: %r", name);
}

void
main(int argc, char **argv)
{
	int i, fd;

	ARGBEGIN{
	default:
		fprint(2, "usage: %s [file ...]\n", argv0);
		exits("usage");
	}ARGEND

	if(argc == 0)
		copy(0, "<stdin>");
	for(i = 0; i < argc; i++){
		fd = open(argv[i], OREAD);
		if(fd < 0)
			sysfatal("open %s: %r", argv[i]);
		copy(fd, argv[i]);
		close(fd);
	}
	exits(nil);
}
```

### Network
The network is a file system under `/net`; use the library.
| Function | Purpose |
|---|---|
| `dial("tcp!host!80", nil, nil, nil)` | connect; returns a data descriptor |
| `announce("tcp!*!8000", adir)` | prepare to listen |
| `listen(adir, ldir)` | wait for a call |
| `accept(ctl, ldir)` / `reject` | take or refuse it |
| `netmkaddr(addr, defnet, defservice)` | fill in defaults (returns static storage) |

### Adding or changing a system call
Change all of these together: `libc/9syscall/sys.h`; the library stubs and prototype (`sys/include/libc.h`); the table and implementation in `sys/src/9k/port` (and `sys/src/9/port` for arm64); argument tracing in `syscallfmt.c`. Existing binaries depend on numbers and argument widths, so do not renumber or widen them.

## 5.2 Threads and formatted printing

### libthread model
`#include <thread.h>`, sources in `sys/src/libthread`.
- A **proc** is a kernel process sharing memory with the others.
- A **thread** is a coroutine within a proc. Only one thread of a proc runs at a time; it yields when it blocks on a thread operation or calls `yield()`.
- A thread that makes a blocking system call stops its whole proc. Use a separate proc or an `Ioproc`.
- Data shared between threads of one proc needs no lock if you do not yield in the middle; data shared between procs does.

Define `threadmain` instead of `main`. The main stack defaults to 8 KiB; set the global `mainstacksize` to change it.

```c
#include <u.h>
#include <libc.h>
#include <thread.h>

void
producer(void *v)
{
	Channel *c = v;
	ulong i;

	for(i = 1; i <= 3; i++)
		sendul(c, i);
	sendul(c, 0);
}

void
threadmain(int, char**)
{
	Channel *c;
	ulong v;

	c = chancreate(sizeof(ulong), 0);
	if(c == nil)
		sysfatal("chancreate: %r");
	proccreate(producer, c, 8192);
	while((v = recvul(c)) != 0)
		print("%lud\n", v);
	threadexitsall(nil);
}
```

| Function | Purpose |
|---|---|
| `threadcreate(f, arg, stack)` | new thread in this proc |
| `proccreate(f, arg, stack)` / `procrfork(..., flags)` | new proc |
| `chancreate(elemsize, n)` | channel; `n = 0` is unbuffered |
| `send`, `recv`, `sendp`, `recvp`, `sendul`, `recvul` | blocking operations |
| `nbsend`, `nbrecv`, ... | non-blocking |
| `chanclose`, `chanfree` | close and release |
| `alt(Alt[])` | wait on several; end the array with `CHANEND` (block) or `CHANNOBLK` |
| `threadexits`, `threadexitsall` | end thread / program |
| `threadint`, `threadkill` | interrupt or kill a thread |
| `procexec`, `procexecl`, `threadspawn` | run programs |
| `threadwaitchan` | receive child exit messages |
| `ioproc`, `ioread`, `iowrite`, `iodial`, `iosleep` | blocking work in a helper |

`Ref` with `incref`/`decref` gives reference counts.

### Locks without libthread
`lock` (spin, for very short sections), `qlock` (queueing), `rlock`/`wlock` (readers-writers), and `rsleep`/`rwakeup`/`rwakeupall` on a `Rendez` whose `l` field points to a `QLock`. Always re-test the condition in a loop after `rsleep`.

### Formatted printing
| Function | Destination |
|---|---|
| `print`, `fprint(fd, ...)` | descriptor |
| `sprint`, `snprint`, `seprint(p, e, ...)` | buffer (prefer the bounded forms) |
| `smprint` | allocated string; `free` it |
| `Bprint` (`<bio.h>`) | buffered; remember `Bflush` or `Bterm` |

| Verb | Argument |
|---|---|
| `%d %x %X %o %b` | integer |
| `%c`, `%C` | character, `Rune` |
| `%s`, `%S` | string, `Rune` string |
| `%q`, `%Q` | quoted (after `quotefmtinstall()`) |
| `%e %f %g %E %G` | `double` |
| `%p` | pointer |
| `%r` | current error string |
| `%n` | stores the count so far |
| `%%` | a percent sign |

Flags: `u` unsigned, `l` long, `ll` vlong, `h` short, `-` left-justify, `#` alternate form, `,` digit grouping, `+`, space. Width and precision may be `*`.

Because `u` is a flag, write `%ud`, `%lud`, `%llux`; C's `%u` alone is wrong.

Custom verbs:
```c
typedef struct Point3 Point3;
struct Point3 { int x, y, z; };
#pragma varargck type "P" Point3

static int
Pfmt(Fmt *f)
{
	Point3 p;

	p = va_arg(f->args, Point3);
	return fmtprint(f, "(%d %d %d)", p.x, p.y, p.z);
}
/* at startup: fmtinstall('P', Pfmt); */
```

## 5.3 Error handling

### User space
Failure is signalled by -1 or `nil`; the reason is a string of at most `ERRMAX` = 128 bytes held per process. There are no error numbers.

| Function | Use |
|---|---|
| `%r` | print the error |
| `rerrstr(buf, n)` | copy it |
| `werrstr(fmt, ...)` | set it; `werrstr("parse config: %r")` adds context |
| `errstr(buf, n)` | swap the buffer with the error string |
| `sysfatal(fmt, ...)` | print `argv0: message` and exit with it |
| `perror(s)` | print `s: error` |

To distinguish errors, match the text (`strstr(err, "does not exist")`). Read `%r` immediately: a later call may overwrite it.

### Cleanup pattern
```c
int
load(char *name)
{
	int fd;
	char *buf;

	fd = open(name, OREAD);
	if(fd < 0)
		return -1;
	buf = malloc(4096);
	if(buf == nil){
		close(fd);
		return -1;
	}
	if(read(fd, buf, 4096) < 0){
		werrstr("load %s: %r", name);
		free(buf);
		close(fd);
		return -1;
	}
	free(buf);
	close(fd);
	return 0;
}
```

### Kernel
The kernel uses a per-process stack of labels (`NERR` = 64 deep). `waserror()` saves a label and returns 0; `error(str)` returns to the newest label, making `waserror()` return 1 there.

```c
c = namec(name, Aopen, OREAD, 0);
if(waserror()){
	cclose(c);
	nexterror();
}
p = smalloc(n);
if(waserror()){
	free(p);
	nexterror();
}
work(c, p);
poperror();
free(p);
poperror();
cclose(c);
```

Rules:
1. Every `waserror` needs a matching `poperror` or `nexterror`. The kernel panics with `error stack` if a system call returns with labels left.
2. Never `return`, `break` or `goto` out of a protected region without `poperror`.
3. Decide which function owns each lock, reference and allocation, and release it at that level.
4. Declare `volatile` locals that are changed after `waserror` and read in the handler.
5. Anything that can sleep can raise `Eintr`.
6. Never trust user pointers or lengths: use `validaddr`, `validnamedup`, and check integer overflow.

### Kernel error strings (`sys/src/9k/port/error.h`)
The comment after each declaration is the string; `errstr.h` is generated from it.

| Symbol | Text |
|---|---|
| `Enonexist` | file does not exist |
| `Eexist` | file already exists |
| `Eperm` | permission denied |
| `Enotdir` / `Eisdir` | not a directory / file is a directory |
| `Ebadarg` | bad arg in system call |
| `Ebadfd` | fd out of range or not open |
| `Enofd` | no free file descriptors |
| `Ebadexec` | exec header invalid |
| `Emount` / `Eunmount` / `Eunion` | inconsistent mount / not mounted / not in union |
| `Emountrpc` | mount rpc error |
| `Enocreate` | mounted directory forbids creation |
| `Ehungup` | i/o on hungup channel |
| `Eintr` | interrupted |
| `Enomem` / `Enovmem` | kernel allocate failed / virtual memory allocation failed |
| `Enochild` | no living children |
| `Ebadsharp` | unknown device in # filename |
| `Enoattach` | mount/attach disallowed |
| `Ebadctl` / `Ecmdargs` | bad process or channel control request / wrong #args in control message |
| `Eio` | i/o error |

## 5.4 Data types and conventions

### Types (amd64 `u.h`)
| Type | Bits |
|---|---|
| `schar`, `uchar` | 8 |
| `ushort` | 16 |
| `int`, `uint`, `long`, `ulong`, `usize` | 32 |
| `vlong`, `uvlong`, `intptr`, `uintptr` | 64 |
| `u8int`, `u16int`, `u32int`, `u64int` | exact |
| `Rune` | 32-bit code point |

`long` stays 32 bits on 64-bit machines: store pointers only in `uintptr`. `usize` is 32 bits for system call compatibility. Constants of type `vlong` take `LL`.

### Plan 9 C versus ISO C
| Topic | Plan 9 C |
|---|---|
| preprocessor | minimal: `#include`, `#define`, `#ifdef`; no `#if expression` |
| anonymous members | unnamed structs/unions inside structs; a `Lock` member lets you call `lock(&s)` |
| unused parameters | leave unnamed: `void f(int, char *s)` |
| designated initialisers | `.read= fsread` |
| `SET(x)`, `USED(x)` | silence warnings |
| standard headers | no `stdio.h` style programs in new code; libstdio exists for ports |

### Text
All text is UTF-8. Use `Rune`, `chartorune`, `runetochar`, `utflen`, `utfrune`.

### Useful library facilities
`nelem(x)`, `nil`, `ARGBEGIN/ARGEND`, `EARGF(usage())`, `tokenize`, `getfields`, `strdup`, `strecpy`, `qsort`, `malloc`/`mallocz`/`realloc`, `setmalloctag`, `getenv`/`putenv`, `truerand`.

| Library | Header | Purpose |
|---|---|---|
| libbio | `bio.h` | buffered I/O |
| libString | `String.h` | growable strings |
| libregexp | `regexp.h` | regular expressions |
| libavl | `avl.h` | balanced trees |
| libjson | `json.h` | JSON |
| libndb | `ndb.h` | network database |
| libsec | `libsec.h` | cryptography, TLS |
| libmp | `mp.h` | big integers |
| libauth | `auth.h` | factotum client, name spaces |
| libflate | `flate.h` | compression |
| libdraw | `draw.h` | graphics |
| libmach | `mach.h` | object files, debugging |

### Style
- Tabs for indentation; no space between `if`/`for`/`while` and `(`.
- Return type on its own line; function name starts the next line.
- Opening brace of a function on its own line.
- Short lower-case names; constants in `enum`.
- `static` for file-local functions where appropriate.
- Match the file you are editing.
