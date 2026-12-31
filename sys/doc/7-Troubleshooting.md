# 7. Troubleshooting

## 7.1 Error messages and exit status

Exit status is a **string**. Empty means success. In `rc` it is `$status`:

```rc
grep foo file
if(! ~ $status '') echo failed: $status
```

Common kernel error strings come from `sys/src/9k/port/error.h`, for example "file does not exist", "permission denied", "bad arg in system call". Faults arrive as notes beginning `sys: trap:`.

### Host-side messages
| Message | Fix |
|---|---|
| `9660srv: command not found` / `9p: command not found` | install plan9port and put it on `PATH` |
| `boot/qemu: amd64/9k10f.elf missing` | run `./boot/getbin`. The script also suggests `boot/qemu -9fat`, which is not a valid option |
| `usage: boot/qemu [-amd64] [-vga] [-smp n]` | unsupported option |
| `boot/test: no shell prompt` / `console rc never became ready` | read the serial log |
| `boot/test: ... failed` or `timed out` | the last 40 log lines are printed |

### Guest-side symptoms
| Symptom | Check |
|---|---|
| `can't open #9/0` | QEMU's virtio-9p device options |
| `file does not exist` for a program | was it built or imported for this `objtype`? Is it bound into `/bin`? |
| Missing `/mnt`, `/tmp` or `/n` directories | run `./boot/mkdirs` |
| No network | `cat /net/ipifc/0/ctl`, `ip/ipconfig`, `ndb/dns -r` |
| Cannot write files | host permissions, or a union with no `MCREATE` element |
| `exec header invalid` | binary for another architecture, or a damaged file |

## 7.2 Known limitations

- Single user (`glenda`); no CPU server, auth server, rio or APE.
- Only amd64 can be booted with `boot/qemu`. arm64 is built, and its kernel targets the Raspberry Pi 5. riscv64 is not exercised.
- `boot/getbin` imports only amd64 binaries, and needs a third-party download site (or a local image). It runs `killall 9660srv` on exit, which also stops other `9660srv` processes on the host.
- Some tools exist only as imported binaries (`awk`, `compress`, `eqn`, `troff`, and others whose source is not in the tree).
- The smoke test needs Internet access.
- CI is manual only.
- Some inherited scripts and configuration files still mention servers or hardware PeteleOS does not use.
- Limits: 32 CPUs (amd64 kernel), 128-byte error strings, 16 path elements per 9P walk, 16 MB user stack.
- The guest has direct write access to the checkout. Commit your work before risky experiments.

## 7.3 Failed processes and clean-up

### Process states
| State | Meaning | Action |
|---|---|---|
| `Broken` | crashed, kept for debugging | examine, then remove |
| `Stopped` | stopped by a debugger or `stop` | `start name` |
| Waiting on I/O or a rendezvous for too long | possible hang or deadlock | `acid`, `stk()` |

At most **4** broken processes are kept. When a fifth breaks, the oldest is released, so debug promptly.

### Removing processes
The helper scripts **print** commands; pipe them to `rc` to run them:

```rc
broke            # show commands that would remove your broken processes
broke | rc       # run them
kill name | rc   # send a kill note
slay name | rc   # force kill through /proc/pid/ctl
stop name | rc
start name | rc
```

By hand: `echo kill >/proc/123/ctl`.

### Cleaning up after a failed server or build
```rc
rm /srv/name              # remove a stale service entry
unmount /n/name           # detach a dead mount ("i/o on hungup channel")
mk clean                  # remove objects (mk nuke also removes more)
```

A private name space (`rfork n`) disappears with its processes, so mounts made there need no clean-up.

### Shutting down
Use `fshalt` to flush file servers before halting, or `reboot`. Under QEMU with the host directory as root, `Ctrl-a x` ends the machine; finish your writes first. On the host, if a test leaves QEMU running: `pkill -f qemu-system-x86_64` (this stops all such machines).
