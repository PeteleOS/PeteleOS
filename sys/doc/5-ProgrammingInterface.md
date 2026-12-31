# 5. Programming Interface

## 5.1 System calls

Numbers are in `sys/src/libc/9syscall/sys.h`; kernel implementations are in `sys/src/9k/port/sys*.c`. Include `<u.h>` and then `<libc.h>`.

| Group | Calls |
|---|---|
| Files | `open create close pread pwrite seek dup pipe remove fd2path` |
| Metadata | `stat fstat wstat fwstat` |
| Name space | `bind mount unmount chdir` |
| Authentication | `fauth fversion` |
| Processes | `rfork exec exits await sleep alarm rendezvous` |
| Notes | `notify noted` |
| Memory | `brk_ segattach segdetach segfree segflush segbrk` |
| Synchronisation | `semacquire tsemacquire semrelease` |
| Other | `errstr nsec` |

`read` and `write` are library wrappers over `pread`/`pwrite`; `wait` wraps `await`; `dirstat`, `dirread` and friends decode `stat` data into `Dir` structures.

Open modes: `OREAD`, `OWRITE`, `ORDWR`, `OEXEC`, combined with `OTRUNC`, `OCEXEC` (close on exec), `ORCLOSE` (remove on close), and `OEXCL` for `create`. `create` truncates an existing file.

```c
int fd, n;
char buf[8192];

fd = open("/env/user", OREAD);
if(fd < 0)
	sysfatal("open: %r");
while((n = read(fd, buf, sizeof buf)) > 0)
	if(write(1, buf, n) != n)
		sysfatal("write: %r");
if(n < 0)
	sysfatal("read: %r");
close(fd);
```

A call that changes the system call set touches the number list, the kernel tables and implementation (`sys/src/9k/port`, and `sys/src/9/port` for arm64), the libc stubs (`sys/src/libc/9syscall`) and the prototypes. Change them together.

## 5.2 Threads and formatted printing

### libthread
Include `<thread.h>`. A **proc** is a kernel process sharing memory; a **thread** is a cooperative coroutine inside a proc. Threads in one proc never run at the same time and switch only when one blocks or calls `yield()`.

A threaded program defines `threadmain`, not `main`.

```c
#include <u.h>
#include <libc.h>
#include <thread.h>

void
producer(void *v)
{
	Channel *c = v;

	sendul(c, 42);
}

void
threadmain(int, char**)
{
	Channel *c;

	c = chancreate(sizeof(ulong), 0);	/* 0 = unbuffered */
	proccreate(producer, c, 8192);
	print("%lud\n", recvul(c));
	threadexitsall(nil);
}
```

| Function | Purpose |
|---|---|
| `threadcreate`, `proccreate` | new thread / new proc |
| `send`, `recv`, `sendp`, `recvul`, `nbrecv` | channel operations (`nb` = non-blocking) |
| `alt` | wait on several channel operations |
| `threadexits`, `threadexitsall` | end this thread / the whole program |
| `ioproc`, `ioread`, ... | do blocking I/O without stopping the other threads |

Set `mainstacksize` if the main thread needs a large stack. Keep big arrays off thread stacks.

### Formatted printing
`print` writes to fd 1, `fprint` to a given fd, `snprint`/`seprint` to a buffer, `smprint` returns allocated memory. `Bprint` (libbio) does buffered output.

| Verb | Argument |
|---|---|
| `%d %x %o %b` | `int` |
| `%ud` | unsigned int |
| `%ld %lud` | `long`, `ulong` |
| `%lld %llud` | `vlong`, `uvlong` |
| `%s %q` | string, quoted string (call `quotefmtinstall()`) |
| `%c %C` | byte, `Rune` |
| `%S` | `Rune` string |
| `%p` | pointer |
| `%f %e %g` | `double` |
| `%r` | the current error string (no argument) |

Add your own verbs with `fmtinstall`. The compiler checks formats through `#pragma varargck`, so declare it for new printing functions and verbs.

## 5.3 Error handling

### User space
A failing system call returns -1 (or `nil`) and sets a per-process **error string** of at most `ERRMAX` (128) bytes. There are no numeric `errno` codes.

- Print it with `%r`; read it with `rerrstr`.
- Set it in your library code with `werrstr("...: %r")`.
- End a program with `sysfatal("context: %r")`, which prints `argv0: message` and exits with that message.

Check every return value. Report errors on fd 2.

### Kernel
The kernel unwinds with error labels, not return codes. `error(Ebadarg)` jumps to the most recent `waserror()` block.

```c
p = smalloc(n);
if(waserror()){
	free(p);		/* release what this level owns */
	nexterror();		/* propagate */
}
dosomething(p);		/* may call error() */
poperror();			/* every waserror needs one on the normal path */
free(p);
```

Rules:
- Balance every `waserror` with `poperror` or `nexterror` on all paths. Do not `return` out of a protected region without `poperror`.
- Release locks, channel references and memory in the handler. Be clear about which level owns each resource.
- Declare `volatile` any local that changes after `waserror` and is used in the handler.
- Validate user pointers (`validaddr`, `validnamedup`) before use.

Standard strings (`Eperm`, `Enonexist`, `Ebadarg`, ...) are declared in `sys/src/9k/port/error.h`.

## 5.4 Data types and conventions

Types from `<u.h>` (amd64):

| Type | Size in bits |
|---|---|
| `uchar`, `schar` | 8 |
| `ushort` | 16 |
| `uint`, `ulong`, `usize` | 32 |
| `vlong`, `uvlong` | 64 |
| `intptr`, `uintptr` | 64 |
| `u8int u16int u32int u64int` | exact widths |
| `Rune` | 32 (one Unicode code point) |

`long` is 32 bits even on 64-bit machines. Store pointers only in `uintptr`, and never widen `usize` casually: it is part of the system call binary interface.

Conventions:
- `nil` for null pointers; `nelem(x)` for array length; `USED` and `SET` to silence compiler warnings.
- Parse options with `ARGBEGIN ... ARGEND`; `EARGF(usage())` fetches an option argument.
- Text is UTF-8.
- Headers have no include guards in general, so include them once, in the order `u.h`, `libc.h`, then others.
- `#pragma lib` in headers links libraries automatically.
- Style: tabs, function name at the start of its own line with the return type above, `if(x)` without a space, lower-case names without underscores, `enum` for constants.
