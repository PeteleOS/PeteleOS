# 4. Operation Flow

## Overview: from power-on to a prompt

```
QEMU (multiboot)
 -> kernel main()                sys/src/9k/k10/main.c
 -> userinit(): process 1        runs initcode (port/initcode.c)
 -> /boot/boot                   sys/src/9k/boot/boot.c
 -> /amd64/init -t               sys/src/cmd/init.c
 -> rc: termrc, then profile
```

### Kernel initialisation (`main`)
In order: memory map and boot arguments (`asminit`, `multiboot`, `options`), early console, per-CPU tables, kernel mappings and MMU, memory allocators (`meminit`), architecture and traps, console queues, interrupt controllers, ACPI and MP tables, timers, keyboard, FPU, process table (`psinit`), image cache, network links, device reset, page system, `userinit`, then the other processors (`sipi`), and finally the scheduler.

`userinit` builds the first process by hand: groups, a user stack holding the boot arguments, and one text page containing `initcode`. When it is first scheduled, `init0` attaches `#/`, initialises devices, creates `$terminal`, `$cputype`, `$service` and jumps to user mode. `initcode` opens the console as descriptors 0, 1, 2, binds the basic devices and executes `/boot/boot`.

### `boot`
1. Opens the console, binds `#ec` (kernel configuration variables), `#e`, `#s`.
2. Initialises USB unless `nousbboot` is set.
3. Picks a root method: `$nobootprompt` if set, otherwise it prompts `root is from (tcp, local, virtio9p)`.
4. Binds storage devices and reads partition tables.
5. **Authentication** (`bootauth.c`): starts `/boot/factotum` (with `$factotumopts`) and waits for `/mnt/factotum`. If the kernel has no factotum, it writes `glenda` to `#c/hostowner`.
6. **Connect** (`connectroot`): the method returns a descriptor (`virtio9p` opens `#9/0`), `fversion` negotiates 9P, and the descriptor is posted as `#s/boot`.
7. **Name space** (`nsinit`): `fauth`, `mount` on `/root`, then bind `$rootdir` over `/`.
8. Sets the clock, starts swapping.
9. `execinit`: runs `$init` if set, else `/$cputype/init -t` (`-c` for CPU mode, `m` for manual).

### The virtio-9p shim
QEMU serves only the `9P2000.u` dialect; Plan 9 speaks `9P2000`. `sys/src/9k/k10/devvirtio9p.c` rewrites messages in the kernel: it changes the version string and adds the extra fields to `Tattach`, `Tcreate` and `Twstat` on the way out, and converts errors and stat records on the way back. One descriptor chain on the virtqueue carries one request and its reply.

## 4.1 Process creation and execution

Sources: `sys/src/9k/port/sysproc.c`, `proc.c`; `sys/src/libc/9sys/fork.c`.

### `rfork(flags)`
| Flag | Effect | Valid without `RFPROC` |
|---|---|---|
| `RFPROC` | create a process | |
| `RFNOWAIT` | child leaves no exit record | no |
| `RFMEM` | share data and bss | no |
| `RFFDG` / `RFCFDG` | copy / empty descriptor table | yes |
| `RFNAMEG` / `RFCNAMEG` | copy / empty name space | yes |
| `RFENVG` / `RFCENVG` | copy / empty environment | yes |
| `RFNOTEG` | new note group | yes |
| `RFREND` | new rendezvous group | yes |
| `RFNOMNT` | forbid attaches | yes |

A resource without a flag is shared. Asking for both copy and clean is `Ebadarg`. `fork()` is exactly `rfork(RFPROC|RFFDG|RFREND)`: note that the child **shares** the name space and environment.

`rfork` returns the child's pid to the parent and 0 to the child. The child is made ready and the parent yields.

### `exec(name, argv)`
1. Look up `name` with execute permission.
2. Read the header. For `#!`, tokenize the first line (it must fit in the size of an a.out header), add the script path as an argument and open the interpreter.
3. Validate the a.out magic, entry point and segment sizes (`Ebadexec` otherwise).
4. Build the new stack in a temporary segment: a `Tos` structure, argument strings, `argv`.
5. Replace the old segments, close `OCEXEC` descriptors and start at the entry point.

Descriptors, name space, environment and groups survive `exec`.

### Address space (amd64)
| Segment | Location / size |
|---|---|
| text | starts at 2 MiB (`UTZERO`), read-only, shared between processes running the same image |
| data, bss | after text; heap grows with `brk`/`sbrk` |
| stack | 16 MiB (`USTKSIZE`) below `USTKTOP` |

Pages are loaded on demand and copied on write. Page size is 4 KiB.

### Scheduling
Processes have priorities (normal base 10, kernel processes 13); the priority of a CPU-bound process decays. A process tends to return to the processor it last used. Deadline (EDF) scheduling is available through `/proc/<pid>/ctl` (`period`, `deadline`, `cost`, `admit`). Kernel process states are `Dead, Moribund, Ready, Scheding, Running, Queueing, QueueingR, QueueingW, Wakeme, Broken, Stopped, Rendez, Waitrelease`.

### Termination and waiting
`exits(msg)` ends a process; `nil` or `""` is success. If it has a living parent, the kernel queues a wait record (at most 128 per parent; extra ones are discarded).

`await` returns one line: `pid utime stime rtime 'msg'` (times in milliseconds). `wait()` parses it into a `Waitmsg`. For a failure, `msg` is prefixed by the kernel: `name pid: your message`, so test it with `strstr`, or only for being empty. `wait` with no children fails with "no living children".

```c
#include <u.h>
#include <libc.h>

void
main(void)
{
	Waitmsg *w;
	int pid;

	switch(pid = fork()){
	case -1:
		sysfatal("fork: %r");
	case 0:
		execl("/bin/echo", "echo", "hello", nil);
		sysfatal("exec: %r");
	}
	while((w = wait()) != nil){
		if(w->pid == pid)
			break;
		free(w);
	}
	if(w == nil)
		sysfatal("wait: %r");
	if(w->msg[0])
		sysfatal("child: %s", w->msg);
	free(w);
	exits(nil);
}
```

## 4.2 Communication and notification

### Choosing a mechanism
| Mechanism | Between | Carries |
|---|---|---|
| `pipe` | processes sharing descriptors | bytes, both directions |
| `/srv` | unrelated processes | a descriptor |
| `rendezvous` | same rendezvous group | one pointer-sized value each way |
| `semacquire`/`semrelease` | shared memory | counts |
| `Lock`, `QLock`, `RWLock`, `Rendez` | shared memory | mutual exclusion, conditions |
| notes | any process with permission | a short string |
| libthread channels | threads and procs of one program | typed values |

### System call path
The user stub puts the call number (`sys/src/libc/9syscall/sys.h`) in a register and traps. `syscall()` in `k10/syscall.c` copies the arguments from the user stack, runs `systab[n]` under `waserror`, and on failure swaps the kernel error string into place for `errstr`. Before returning it delivers pending notes.

### Sleeping and waking in the kernel
`sleep(r, cond, arg)` blocks on a `Rendez` until `wakeup(r)` or a note. An interrupted sleep raises `error(Eintr)`. Only one process may sleep on a `Rendez` at a time. Do not sleep while holding a spin lock.

### Notes
- Send: `postnote(PNPROC, pid, "interrupt")`, `PNGROUP` for the group, or write to `/proc/<pid>/note` / `notepg`.
- Receive: register with `notify(f)` or `atnotify(f, 1)`.
- A process queues at most 5 notes (`NNOTE`).
- Kernel notes begin with `sys:` and have the program counter appended.

```c
void
handler(void *ureg, char *msg)
{
	USED(ureg);
	if(strcmp(msg, "interrupt") == 0)
		noted(NCONT);	/* carry on */
	noted(NDFLT);		/* take the default action */
}
```

| `noted` argument | Meaning |
|---|---|
| `NCONT` | resume where interrupted |
| `NDFLT` | terminate |
| `NSAVE`, `NRSTR` | used by runtime code to switch context inside a handler |

A handler must leave through `noted` (or `notejmp`); returning normally is an error. Without a handler the process exits. A process killed by a fault it did not handle prints `suicide: ...` and stays in the `Broken` state for debugging.

### Rendezvous
The first caller with a given tag sleeps; the second exchanges values with it and both continue. A note breaks the wait and the result is `~0`.

## 4.3 The 9P protocol

Sources: `sys/include/fcall.h`, `sys/src/libc/9sys/convS2M.c`, `convM2S.c`, `sys/src/9k/port/devmnt.c`, `sys/src/lib9p/srv.c`.

### Encoding
Integers are little-endian. A message is `size[4] type[1] tag[2] body`, where `size` includes itself. Strings are `len[2]` followed by UTF-8 bytes without NUL.

| Constant | Value |
|---|---|
| version | `9P2000` |
| `MAXWELEM` | 16 names per walk |
| `NOTAG`, `NOFID` | all ones |
| `IOHDRSZ` | 24 |
| default maximum message (kernel and lib9p) | 16 KiB + 24 |

### Messages
| T (type) | Fields | R fields |
|---|---|---|
| `Tversion` 100 | msize, version | msize, version |
| `Tauth` 102 | afid, uname, aname | aqid |
| `Tattach` 104 | fid, afid, uname, aname | qid |
| `Rerror` 107 | | ename (string) |
| `Tflush` 108 | oldtag | |
| `Twalk` 110 | fid, newfid, names | qids |
| `Topen` 112 | fid, mode | qid, iounit |
| `Tcreate` 114 | fid, name, perm, mode | qid, iounit |
| `Tread` 116 | fid, offset, count | count, data |
| `Twrite` 118 | fid, offset, count, data | count |
| `Tclunk` 120 | fid | |
| `Tremove` 122 | fid | |
| `Tstat` 124 | fid | stat |
| `Twstat` 126 | fid, stat | |

### Rules a server must follow
- `version` comes first and resets the connection.
- A walk that fails on the first name returns an error; one that fails later returns the qids reached, and `newfid` is not created.
- `clunk` and `remove` always release the fid, even on error.
- After `Rflush`, no reply to the old tag may follow.
- Directory reads return whole stat records, starting at offset 0 or where the previous read ended.

### Qid and stat
`Qid { uvlong path; ulong vers; uchar type; }`. Type bits: `QTDIR 0x80`, `QTAPPEND 0x40`, `QTEXCL 0x20`, `QTAUTH 0x08`, `QTTMP 0x04`. A `Dir` adds mode (`DMDIR`, `DMAPPEND`, ...), times, length, name, owner, group, last modifier.

### Inside the mount driver
1. A system call on a mounted file reaches `devmnt`, which builds a `T` message with a fresh tag.
2. It writes the message to the server channel.
3. One waiting process at a time reads replies and hands each to its owner by tag.
4. `Rerror` becomes the system call's error string; a reply of the wrong type is "mount rpc error".
5. If a note interrupts the wait, the driver sends `Tflush`.

### Trace of `cat /n/x/file`
```
Twalk  fid=0 newfid=1 names="file"
Rwalk  qid
Topen  fid=1 mode=OREAD
Ropen  qid iounit
Tread  fid=1 offset=0 count=n      (repeat until count 0)
Tclunk fid=1
```
