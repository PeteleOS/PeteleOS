# 13. Testing

Sources: `boot/test`, `usr/glenda/bin/rc/{buildall,smoke}`, `usr/glenda/src/smoke`, `.github/workflows/ci.yml`.

## 13.1 What exists

| Layer | What it checks |
|---|---|
| `./boot/test build` | the whole tree and both kernels compile, on a booted system |
| `./boot/test smoke -amd64` | a program compiled in the guest runs correctly |
| CodeQL workflow | static analysis, run by hand |
| CI workflow | the two `boot/test` steps, run by hand |

`smoke.c` runs six checks in order and stops at the first failure:

| Function | Checks |
|---|---|
| `verify` | compiler arithmetic, `vlong`/`double` conversion, print and parse agreement |
| `memory` | allocator blocks are distinct and intact |
| `processes` | `fork`, scheduling, `wait` |
| `pipes` | a byte stream through a pipe |
| `files` | write, read and remove a file over 9P |
| `network` | `dial` and an HTTP request to `example.com` |

Each prints through `ok()`; `fail()` reports and exits. The last line is `smoke: all ok`.

## 13.2 Extending smoke.c

1. Write `void name(void)` in `usr/glenda/src/smoke/smoke.c`.
2. Call `fail("what: %r")` on any problem and `ok("name")` at the end.
3. Call it from `main` before the final message, before `network` if it does not need the network.

Example: notes and error strings.
```c
static int caught;

static int
onnote(void*, char *msg)
{
	if(strcmp(msg, "alarm") == 0){
		caught = 1;
		return 1;	/* handled */
	}
	return 0;
}

void
notes(void)
{
	int p[2], n;
	char c;

	if(open("/nonexistent", OREAD) >= 0)
		fail("open of a missing file succeeded");

	if(pipe(p) < 0)
		fail("pipe: %r");
	atnotify(onnote, 1);
	alarm(100);
	n = read(p[0], &c, 1);
	alarm(0);
	atnotify(onnote, 0);
	if(n >= 0 || !caught)
		fail("alarm did not interrupt read");
	close(p[0]);
	close(p[1]);
	ok("notes");
}
```
Good tests are deterministic, finish in seconds, clean up their files, need no network, and use a fixed random seed. The task timeout for smoke is 600 s. The example has not been compiled.

For a larger test, add a separate program with its own `mkfile` and call it from `usr/glenda/bin/rc/smoke`, exiting non-zero on failure.

Try a test before wiring it in:
```rc
cd /usr/glenda/src/smoke
mk smoke && ./smoke
```

## 13.3 Testing kernel changes

### Recommended cycle
```sh
cp amd64/9k10f.elf /tmp/9k10f.elf.good      # on the host: keep a working kernel
```
```rc
cd /sys/src/9k/k10 && mk 'CONF=k10f' && cp 9k10f 9k10f.elf /amd64/   # in the guest
```
```sh
./boot/test smoke -amd64                    # on the host: boots the new kernel
```
If it does not boot: `cp /tmp/9k10f.elf.good amd64/9k10f.elf`.

`./boot/test build` runs `buildall`, which also **installs** the newly built kernels in `/amd64`; the next boot uses them.

### What to vary
| Variation | Finds |
|---|---|
| `./boot/qemu -smp 1` and `-smp 16` | races, missing locks |
| less memory (edit `mem=`) | unchecked allocations |
| without KVM | timing assumptions |
| repeated fork/pipe loops | leaks and reference errors |
| interrupting blocked calls (`Del`, `kill`) | error path bugs |
| bad arguments via `syscall` or writes to `ctl` files | missing validation |

```rc
for(i in `{seq 1 1000}) echo x | cat >/dev/null
for(f in /proc/*/ctl) echo bogus >$f >[2]/dev/null   # must only return errors
cat /dev/swap                                        # watch memory between runs
```

Keep the serial log and search it for `panic`, `lock ... loop`, `ilockdepth`, `suicide`.

For a device or driver, write a small program that opens, reads, writes and closes every file, including offsets beyond the end and zero and huge counts.

## 13.4 What is not tested

Nothing automated covers:
- arm64 at run time (it is only compiled), and riscv64 at all;
- the Raspberry Pi drivers;
- most commands and libraries (no unit tests for libc, lib9p, libsec, libndb, ...);
- `rc` itself and the startup scripts beyond "the system reaches a prompt";
- the IP stack beyond one TCP connection; no IPv6, UDP, DHCP or DNS cases;
- TLS, SSH, authentication and factotum;
- fossil, venti, disk drivers (QEMU is started without a disk);
- graphics (`-vga`), USB;
- serial and mouse input;
- hostile input to parsers (no fuzzing);
- stress, concurrency and long running behaviour;
- performance.
