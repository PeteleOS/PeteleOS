# 4. Operation Flow

## Boot sequence
1. QEMU loads the kernel (multiboot).
2. The kernel starts `/boot` (`sys/src/9k/boot/boot.c`), which is embedded in the kernel.
3. `boot` picks a method (here `virtio9p`, which opens `#9/0`), starts authentication (factotum), negotiates the 9P version, posts the connection as `#s/boot` and mounts the root.
4. `boot` executes `/amd64/init -t` (the `init` environment variable overrides this).
5. `init` (`sys/src/cmd/init.c`) raises its priority, sets `cputype`, `objtype`, `service` and `timezone`, builds the name space, and starts `rc` to run `termrc` and the profile. If that shell exits, `init` starts another.

QEMU serves the 9P2000.u dialect while Plan 9 speaks plain 9P2000. A small shim in `sys/src/9k/k10/devvirtio9p.c` translates between them.

## 4.1 Process creation and execution

Processes are created with `rfork(flags)` and replaced with `exec`. `fork()` is `rfork` with a standard set of flags.

| Flag | Effect |
|---|---|
| `RFPROC` | create a new process (without it, the flags change the caller) |
| `RFFDG` / `RFCFDG` | copy / start with an empty file descriptor table |
| `RFNAMEG` / `RFCNAMEG` | copy / start with an empty name space |
| `RFENVG` / `RFCENVG` | copy / start with an empty environment |
| `RFMEM` | share data and bss with the parent |
| `RFNOTEG` | new note group |
| `RFREND` | new rendezvous group |
| `RFNOWAIT` | parent will not wait for the child |
| `RFNOMNT` | forbid further mounts |

Without a copy or clean flag, the resource is **shared**. Each copy/clean pair is mutually exclusive, and `RFMEM` and `RFNOWAIT` require `RFPROC`. The kernel code is `sysrfork` in `sys/src/9k/port/sysproc.c`.

`exec(name, argv)`:
1. opens the file with execute permission;
2. if it starts with `#!`, opens the named interpreter and passes the script as an argument;
3. checks the a.out header and segment sizes;
4. builds a new stack (up to 16 MB) with the arguments and switches to the new image.

A process ends with `exits(msg)`. `nil` or `""` means success; any other string describes the failure. The parent collects it with `wait()` (a `Waitmsg` with `pid`, times and `msg`) or `waitpid()`.

```c
#include <u.h>
#include <libc.h>

void
main(void)
{
	Waitmsg *w;

	switch(fork()){
	case -1:
		sysfatal("fork: %r");
	case 0:
		execl("/bin/echo", "echo", "hello", nil);
		sysfatal("exec: %r");
	}
	w = wait();
	if(w == nil)
		sysfatal("wait: %r");
	if(w->msg[0])
		fprint(2, "child failed: %s\n", w->msg);
	free(w);
	exits(nil);
}
```

## 4.2 Communication and notification

| Mechanism | Use |
|---|---|
| `pipe(fd)` | bidirectional byte stream between related processes |
| `/srv` | publish a descriptor so unrelated processes can use it |
| `rendezvous(tag, value)` | two processes meet on a tag and swap values |
| `semacquire`, `semrelease` | counting semaphores in shared memory |
| `lock`, `QLock`, `RWLock` | locks for processes sharing memory |
| notes | asynchronous signals carrying text |
| channels (libthread) | typed message passing |

### Notes
Send with `postnote(PNPROC, pid, "interrupt")`, or `PNGROUP` for a whole group, or write to `/proc/<pid>/note` or `/proc/<pid>/notepg`. Catch them with `notify` or `atnotify`. A handler must finish with `noted()`:

```c
void
handler(void *ureg, char *msg)
{
	USED(ureg);
	if(strcmp(msg, "interrupt") == 0)
		noted(NCONT);	/* continue */
	noted(NDFLT);		/* default: terminate */
}
```

Kernel-generated notes start with `sys:` (for example a memory fault). A note interrupts a blocking system call, which then fails.

## 4.3 The 9P protocol

9P is a request/response protocol. Every request is a `T` message and its reply an `R` message with the same **tag**. An error reply is `Rerror` with a text string. Definitions are in `sys/include/fcall.h`.

| Messages | Purpose |
|---|---|
| `version` | agree on message size and protocol (`9P2000`); first exchange |
| `auth` | obtain a fid for authentication |
| `attach` | connect a user to the root of a tree |
| `walk` | follow up to 16 path elements, creating a new fid |
| `open`, `create` | prepare a fid for I/O |
| `read`, `write` | transfer data at an offset |
| `clunk` | release a fid |
| `remove` | delete the file and release the fid |
| `stat`, `wstat` | read or change metadata |
| `flush` | cancel an outstanding request |

A `cat file` on a mounted service becomes:

```
Twalk  fid=root newfid=1 "file"
Topen  fid=1 mode=OREAD
Tread  fid=1 offset=0 count=n      (repeated until count 0)
Tclunk fid=1
```

The kernel side is the mount driver, `sys/src/9k/port/devmnt.c`. User-space marshalling uses `convS2M` and `convM2S`.
