# 10. Kernel Development

Sources: `sys/src/9k` (amd64). The arm64 kernel in `sys/src/9` is a separate tree with the same ideas; port fixes to both.

A kernel mistake does not kill one program: it corrupts memory, deadlocks processors or opens a security hole. Read 5.3 (error labels) before this section.

## 10.1 Orientation and the build

### Contexts
| Context | `up` | May sleep or `qlock` | May fault on user memory |
|---|---|---|---|
| process in a system call | the process | yes | yes |
| kernel process (`kproc`) | the kproc | yes | no user memory |
| interrupt handler | whatever was interrupted | **no** | **no** |
| early boot | nil | no | no |

`m` is the per-processor `Mach`; `up` is the current `Proc`.

### How a configuration becomes a kernel
`sys/src/9k/k10/k10f` is read by the awk script `sys/src/9k/mk/parse`, which generates:
- `k10f.c`: the `devtab[]` of configured devices and the calls to driver `…link()` functions;
- `../port/systab.c`: the system call table, from `libc/9syscall/sys.h`;
- `errstr.h`: error strings from the comments in `port/error.h`.

Rules are in `sys/src/9k/mk/portmkfile`.

```rc
cd /sys/src/9k/k10 && mk 'CONF=k10f'
```

## 10.2 Adding a device

A device is a `Dev` table of functions (`port/portdat.h`):
`dc, name, reset, init, shutdown, attach, walk, stat, open, create, close, read, bread, write, bwrite, remove, wstat, power, config`.

`port/dev.c` supplies defaults: `devreset`, `devinit`, `devshutdown`, `devattach`, `devwalk`, `devstat`, `devopen`, `devcreate`, `devbread`, `devbwrite`, `devremove`, `devwstat`, `devdirread`.

### A complete example: `#h`, serving one read/write file
Create `sys/src/9k/port/devhello.c`:
```c
#include	"u.h"
#include	"../port/lib.h"
#include	"mem.h"
#include	"dat.h"
#include	"fns.h"
#include	"../port/error.h"

enum
{
	Qdir,
	Qmsg,
};

static Dirtab hellodir[] = {
	".",	{Qdir, 0, QTDIR},	0,	DMDIR|0555,
	"msg",	{Qmsg},			0,	0600,
};

static QLock hellolock;
static char hellomsg[64] = "hello\n";

static Chan*
helloattach(char *spec)
{
	return devattach('h', spec);
}

static Walkqid*
hellowalk(Chan *c, Chan *nc, char **name, int nname)
{
	return devwalk(c, nc, name, nname, hellodir, nelem(hellodir), devgen);
}

static long
hellostat(Chan *c, uchar *db, long n)
{
	return devstat(c, db, n, hellodir, nelem(hellodir), devgen);
}

static Chan*
helloopen(Chan *c, int omode)
{
	return devopen(c, omode, hellodir, nelem(hellodir), devgen);
}

static void
helloclose(Chan*)
{
}

static long
helloread(Chan *c, void *a, long n, vlong off)
{
	switch((ulong)c->qid.path){
	case Qdir:
		return devdirread(c, a, n, hellodir, nelem(hellodir), devgen);
	case Qmsg:
		qlock(&hellolock);
		if(waserror()){
			qunlock(&hellolock);
			nexterror();
		}
		n = readstr(off, a, n, hellomsg);
		poperror();
		qunlock(&hellolock);
		return n;
	}
	error(Egreg);
	return 0;
}

static long
hellowrite(Chan *c, void *a, long n, vlong)
{
	char buf[sizeof hellomsg];

	if((ulong)c->qid.path != Qmsg)
		error(Eperm);
	if(n < 0 || n >= sizeof buf)
		error(Etoobig);
	memmove(buf, a, n);	/* may fault: do it before locking */
	buf[n] = 0;

	qlock(&hellolock);
	memmove(hellomsg, buf, n+1);
	qunlock(&hellolock);
	return n;
}

Dev hellodevtab = {
	'h',
	"hello",

	devreset,
	devinit,
	devshutdown,
	helloattach,
	hellowalk,
	hellostat,
	helloopen,
	devcreate,
	helloclose,
	helloread,
	devbread,
	hellowrite,
	devbwrite,
	devremove,
	devwstat,
};
```
Then:
1. Add `hello` under `dev` in `k10f`. The table name must be `<name>devtab`.
2. Choose a letter no other device uses (section 3.1).
3. Build, boot, then `bind -a '#h' /dev; cat /dev/msg`.

This example has not been compiled; compare it with a small existing device such as `port/devenv.c` or `port/devcap.c` when you build it.

### Device checklist
- Validate `n` and `off` from the caller.
- Copy user data to a kernel buffer **before** taking a spin lock; a page fault while holding one is fatal.
- Free per-channel state in `close`, and remember that `close` runs once per open channel but clones share `aux`: reference count it (`port/devpipe.c` does).
- `smalloc` sleeps until memory is available; `malloc` returns nil and must be checked.
- Check permissions with `devpermcheck`/`devopen`, and check `iseve()` for privileged files.

## 10.3 Adding a driver

Drivers register themselves through a `…link()` function named after the configuration entry.

| Kind | Config section | Register with | Interface |
|---|---|---|---|
| Ethernet | `link` (`etherXXX`) | `addethercard("name", reset)` | `struct Ether` in `k10/etherif.h` |
| Disk | `sd` | an `SDifc` table | `port/sd.h` |
| Serial | `uart` | a `PhysUart` table | `port/portdat.h` |
| Video | `vga` | a `VGAdev` table | `k10/screen.h` |

Example to study: `k10/ether8139.c` (see 12.3). PCI devices are found with `pcimatch`; map registers with `vmap`; enable bus mastering with `pcisetbme`.

Device memory and DMA:
- Use `PCIWADDR(va)` for the physical address given to hardware.
- Order descriptor writes with `coherence()` before handing ownership to the device.
- Never trust a length or index read from the device without bounding it.

## 10.4 Adding a system call

1. `sys/src/libc/9syscall/sys.h`: add `#define NAME n` with a number never used before.
2. `sys/include/libc.h`: add the prototype.
3. `sys/src/libc/9syscall/mkfile`: run `mk install` there to regenerate the assembly stubs from `sys.h`, then rebuild libc.
4. `sys/src/9k/port/sys*.c`: implement `void sysname(Ar0 *ar0, va_list list)`. The kernel function name is `sys` plus the lower-case call name.
5. `sys/src/9k/mk/parse` (`mksystab`) generates `systab[]`; check that the return type of the new call is handled there.
6. `port/syscallfmt.c`: format the arguments for tracing.
7. Repeat for `sys/src/9/port` (arm64).

Template:
```c
void
sysexample(Ar0* ar0, va_list list)
{
	char *name;
	usize n;

	/* int example(char *name, usize n); */
	name = va_arg(list, char*);
	n = va_arg(list, usize);

	name = validaddr(name, 1, 0);
	name = validnamedup(name, 1);
	if(waserror()){
		free(name);
		nexterror();
	}
	/* ... */
	USED(n);
	poperror();
	free(name);

	ar0->i = 0;
}
```
Read arguments with exactly the width user space passes (`usize` is 32 bits). `validaddr` (`port/fault.c`) does not raise an error on a bad pointer: it **kills the calling process** (`suicide: invalid address`), so call it before you acquire anything.

Think first whether a file in an existing device would do. A new system call must be maintained in both kernels and in libc forever.

## 10.5 Locking rules

### Primitives
| Lock | Waits by | Interrupts | Use for |
|---|---|---|---|
| `lock`/`unlock` | spinning | unchanged | very short sections, never taken by interrupt handlers |
| `ilock`/`iunlock` | spinning | disabled | data shared with interrupt handlers |
| `canlock` | no wait | unchanged | try-lock, used to break ordering cycles |
| `qlock`/`qunlock` | sleeping | | long sections, anything that may sleep |
| `rlock`/`wlock` | sleeping | | many readers, few writers; a queued writer blocks new readers |
| `sleep`/`wakeup` (`Rendez`) | sleeping | | waiting for a condition |
| `ainc`/`adec`, `incref`/`decref` | | | counters and references |

### Rules
1. **Never sleep while holding a spin lock.** No `qlock`, `smalloc`, `malloc` that may block, `sleep`, `sched` or user memory access. `qlock` prints a warning if `nlocks` or `ilockdepth` is non-zero.
2. **Pair correctly.** `unlock` of an `ilock` and the reverse are reported on the console.
3. If an interrupt handler takes a lock, every other user must use `ilock`, or the handler can spin forever on the processor that holds it.
4. Release on error: every `error()` path out of a `qlock` needs a `waserror` handler.
5. A spin of 100 million iterations prints `lock ... loop ... held by pc`; treat it as a deadlock report.
6. `sched()` is delayed while spin locks are held, so keep sections short.

## 10.6 Lock ordering

The kernel has no global lock hierarchy document and no run-time order checker. Order is local to each subsystem. Follow these rules:

1. Find every place that takes both locks you care about, and use the same order.
2. If you must go against the order, use `canlock`/`canqlock`, and on failure release everything and retry.
3. Sleeping locks come **before** spin locks: you may `lock` while holding a `qlock`, never the reverse.
4. Do not call out to another subsystem, a device method or a 9P operation while holding a lock unless you know what it takes.

Orders visible in the code:
| Outer | Inner | Where |
|---|---|---|
| `Pgrp.ns` (RWlock) | `Mhead.lock` | name space changes, `port/chan.c`, `port/pgrp.c` |
| `Proc.debug` (QLock) | the process' `rlock` | `postnote`, `port/proc.c` |
| `Proc.seglock` | `Segment` lock | `fork`, `exec`, segment calls |
| `Ipifc` lock / `Conv` QLock | protocol internals | `ip/` |

Verify the order in the current source before relying on this table; it records observed practice, not an enforced contract.

Common ordering mistake: calling `cclose` (which may send a `Tclunk` and sleep) while holding a lock. Drop the lock, then close.

## 10.7 Interrupt handling

### Registration
```c
v = intrenable(irq, handler, arg, tbdf, "name");
...
intrdisable(v);
```
`intrenable` returns nil on failure. Handlers have the type `void f(Ureg*, void*)`.

### Dispatch (`trap` in `k10/trap.c`)
Handlers chained on one vector are all called, then the controller gets the end-of-interrupt. After a non-clock interrupt the current process may be preempted. Interrupts can be shared, so a handler must check that its own device raised it.

### Rules for handlers
- No sleeping, no `qlock`, no `error()`, no user memory.
- Use `iallocb` for buffers, and cope with nil.
- Use `ilock`, `iprint` instead of `print` when debugging.
- Do the minimum: acknowledge the device, move data to a queue (`qpass`, `qiwrite`), `wakeup` a kproc.
- `intrdisable` calls the handler once with a nil `Ureg` while holding the vector lock; tolerate that.

### Sleep and wakeup
```c
static int
ready(void *a)
{
	Ctlr *c = a;
	return c->done;
}

/* process side */
sleep(&ctlr->r, ready, ctlr);

/* interrupt side */
ctlr->done = 1;
wakeup(&ctlr->r);
```
Set the condition before `wakeup`; `sleep` re-checks it under the locks, so no wakeup is lost.

### Traps from user programs
An exception in user mode becomes the note `sys: trap: <name>` with `NDebug`. An unexpected exception in the kernel dumps registers and panics.

## 10.8 Testing and review

1. Build with `mk 'CONF=k10f'` and read every warning.
2. Boot the new kernel (section 13.3).
3. Test error paths: bad pointers, huge and negative sizes, interrupt the process (`Del`) while it blocks, run with `-smp 1` and `-smp 8`.
4. Apply the fix to `sys/src/9` if the same code exists there.
5. In the commit message, state who owns each lock, reference and buffer on each exit path.

### Frequent kernel bugs, taken from this repository's history
| Bug | Example fix |
|---|---|
| freeing in the branch and again in the error handler | `devcap.c`: set `p = nil` after `free(p)` before `error()` |
| freeing the old buffer before the new allocation succeeds | `devsegment.c`, `devdraw.c`: clear the pointer or allocate first |
| `error()` while a lock is held | `ip/devip.c`, `ip/ipifc.c`: add `waserror` with unlock |
| control message with no arguments | `ip/iproute.c`: check `cb->nf < 1` |
| packet length smaller than its headers | `ip/icmp.c`, `ip/ipv6.c` |
