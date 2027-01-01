# 7. Troubleshooting

## 7.1 Error messages and exit status

### Exit status
A process exits with a string; empty means success. In `rc` it is `$status`. In a pipeline the statuses are joined with `|`.
```rc
cmp a b >/dev/null
if(! ~ $status '') echo differ: $status
grep -s foo file || echo no match
exit 'reason'
```
A parent sees a failure as `name pid: message`.

### Host messages
| Message | Cause and fix |
|---|---|
| `9660srv: command not found`, `9p: command not found` | install plan9port and add it to `PATH` |
| `boot/getbin: X: no such file` | wrong image path |
| `boot/qemu: amd64/9k10f.elf missing` | run `./boot/getbin` or restore your kernel. The script's hint about `boot/qemu -9fat` is wrong: that option does not exist |
| `boot/qemu: -smp needs a number` | give a number |
| `usage: boot/qemu [-amd64] [-vga] [-smp n]` | unknown option |
| `boot/test: no shell prompt` / `console rc never became ready` | the guest did not reach `rc`: read the log |
| `boot/test: ... failed` / `timed out` / `qemu exited` | read the last lines of the log |

### Boot messages
| Message | Meaning |
|---|---|
| `boot method X not found` | wrong `nobootprompt` |
| `can't connect to file server` / `can't open #9/0` | the virtio-9p device is missing |
| `can't init 9P` | version negotiation failed |
| `mount /`, `bind /`, `second bind /` (fatal) | the root tree could not be attached |
| `panic: boot process died: ...` | the first process exited |
| `init: exec error` | `rc` cannot be run: check `amd64/bin/rc` |
| `init: rc exit status: ...` | the startup shell failed |

### Guest errors
| Message | What to check |
|---|---|
| `file does not exist` | path, and the name space (`ns`); for commands, the binary for this `objtype` |
| `permission denied` | owner and mode (`ls -l`), host permissions |
| `mounted directory forbids creation` | no union member bound with `-c` |
| `exec header invalid` | wrong architecture or damaged file |
| `i/o on hungup channel` | the server behind a mount has died |
| `mount rpc error` | the server sent an invalid reply |
| `mount/attach disallowed` | the process group has `RFNOMNT` |
| `no living children` | `wait` without children |
| `interrupted` | a note arrived during a system call |
| `virtual memory allocation failed` | address space or limit exceeded |
| `suicide: sys: trap: ...` | the program crashed; see 6.3 |
| `bad sys call number N` | binary does not match the kernel |

### Common problems
| Symptom | Action |
|---|---|
| Commands missing from `/bin` | `bind /$cputype/bin /bin; bind -a /rc/bin /bin` |
| `/n/x` or `/mnt` directory missing | run `./boot/mkdirs` on the host |
| No network | `cat /net/ipifc/0/ctl`; `ip/ipconfig`; `ndb/dns -r`; `ndb/csquery` |
| Wrong time | `$timezone`, `adm/timezone/local`, `9aux/timesync` |
| Broken startup after editing a script | revert the file on the host with `git checkout -- <file>` |
| New kernel does not boot | restore the old `amd64/9k10f.elf` on the host |
| Very slow guest | make `/dev/kvm` writable |

## 7.2 Known limitations

### By design
- One user, no login password, no CPU or auth server, no rio, no APE.
- `factotum` runs without secstore.

### Platform
- `boot/qemu` boots only amd64. arm64 is compiled and has a Raspberry Pi 5 kernel; riscv64 has headers and build rules only.
- `boot/getbin` imports only amd64 binaries.

### Tooling
- The build depends on binaries from a third-party CD image, downloaded over HTTP without verification.
- `boot/getbin` runs `killall 9660srv`; `boot/getbin` and `boot/test` assume a Unix-like host.
- Some programs exist only as imported binaries (`acid`, `awk`, `compress`, `eqn`, `troff` among them).
- The smoke test needs Internet access; CI is manual.
- Header dependencies are not tracked automatically.

### Fixed limits
| Limit | Value |
|---|---|
| processors (amd64) | 32 |
| error string | 128 bytes |
| names per 9P walk | 16 |
| default 9P message | 16 KiB + 24 |
| queued notes per process | 5 |
| queued wait records per parent | 128 |
| retained broken processes | 4 |
| kernel error labels | 64 |
| user stack (amd64) | 16 MiB |

### Other cautions
- The guest writes directly into your checkout.
- Some inherited files still refer to CPU servers, venti, or hardware this system does not use (`rc/bin/termrc.local` contains placeholders such as `DOM.EXAMPLE.COM`; `lib/ndb/local` names an old Bell Labs server).
- Fixes may need to be made twice, in `sys/src/9k` and `sys/src/9`.

## 7.3 Failed processes and cleanup

### States that need attention
| `ps` state | Meaning | Action |
|---|---|---|
| `Broken` | crashed, kept for debugging | inspect, then remove |
| `Stopped` | stopped by debugger or `stop` | `start name` |
| `Rendez`, `Wakeme`, `Queueing` for a long time | possibly deadlocked | `acid pid`, `stk()` |

Only 4 broken processes are kept; a new one releases the oldest.

### Removing processes
These scripts **print** commands. Inspect them, then pipe to `rc`:

| Script | Prints |
|---|---|
| `broke [user]` | `kill` commands for broken processes |
| `kill name` | writes of `kill` to `note` (a note that a program can catch) |
| `slay name` | writes of `kill` to `ctl` (cannot be caught) |
| `stop name`, `start name` | `stop` / `start` control messages |

```rc
broke            # review
broke | rc       # execute
slay myserver | rc
echo kill >/proc/123/ctl
echo kill >/proc/123/notepg    # the whole note group
```
They only match processes owned by you. Never kill `fossil`, `factotum`, `mntgen`, `cs` or `dns` casually; `termrc` marks them with `dontkill`.

### Cleaning up
| Leftover | Remedy |
|---|---|
| stale `/srv/name` | `rm /srv/name` |
| dead mount | `unmount /n/name` |
| objects from a build | `mk clean` or `mk nuke` in that directory, `git status` on the host |
| experimental binds | exit the shell that did `rfork n` |
| stray QEMU on the host | `pkill -f 'qemu-system-x86_64.*mac=52:54:00:12:34:56'` |

### Memory exhaustion
Allocation failures show up as errors such as "virtual memory allocation failed". If one process is taking all memory, typing `Ctrl-t Ctrl-t k` on the console kills the largest eligible process (`killbig` in `sys/src/9k/port/proc.c`). The console prints `pid: name killed: ...` and the process exits with `Killed: Insufficient physical memory`. To find leaks use `9aux/acidleak`.

### Shutting down
`fshalt` syncs any fossil servers and halts; `reboot` restarts. With the host directory as root, finish writes and press `Ctrl-a x`.

### Reporting a problem
Include: the commit (`git rev-parse HEAD`), host OS and QEMU version, the exact command, the serial log, and for crashes the `stk()` output.
