# 6. Tools and Workflow

## 6.1 Compiler and linker

Each architecture has its own compiler, assembler and linker, chosen by `$objtype/mkfile`:

| objtype | C compiler | Assembler | Linker | Object suffix |
|---|---|---|---|---|
| `amd64` | `6c` | `6a` | `6l` | `.6` |
| `arm64` | `7c` | `7a` | `7l` | `.7` |
| `riscv64` | `jc` | `ja` | `jl` | `.j` |

Cross-compiling is normal: set `objtype`.

```rc
6c -FVw hello.c       # -FVw: extra format, type and warning checks
6l -o hello hello.6
./hello
objtype=arm64 mk      # build for arm64 using a mkfile
```

Libraries are `.a` archives made by `ar`, installed in `/$objtype/lib`. The compiler sources are in `sys/src/cmd/cc` (shared front end) and `6c`, `7c`.

## 6.2 Automated builds

`mk` reads a `mkfile`: targets, prerequisites and `rc` recipes.

A single program:
```
</$objtype/mkfile

TARG=hello
OFILES=hello.$O
HFILES=
BIN=/$objtype/bin

</sys/src/cmd/mkone
```

| Include | For |
|---|---|
| `/sys/src/cmd/mkone` | one program |
| `/sys/src/cmd/mkmany` | several programs from one directory |
| `/sys/src/cmd/mklib` | a library used by commands |
| `/sys/src/cmd/mksyslib` | a system library |

Common targets: `all`, `install`, `installall`, `clean`, `nuke`.

### Building the system
```rc
cd /sys/src && mk install                       # libraries, then commands
cd /sys/src/libc && mk install                  # one library
cd /sys/src/9k/k10 && mk 'CONF=k10f'            # amd64 kernel -> 9k10f, 9k10f.elf
cd /sys/src/9/bcm64 && objtype=arm64 mk 'CONF=pi5'
```

To boot a new amd64 kernel: `cp 9k10f.elf /amd64/` and restart QEMU. Keep a copy of the old one.

`usr/glenda/bin/rc/buildall` builds everything for amd64 and arm64 and cleans up afterwards.

New command directories under `sys/src/cmd` are picked up automatically. A new library must be added to `LIBS` in `sys/src/mkfile`, in dependency order where needed.

`awk`, `compress`, `eqn` and `troff` depended on APE and are skipped by the build; their imported binaries are used.

### Contribution workflow
1. Edit on the host or in the guest; they are the same files. Run `git` on the host.
2. In the guest, run `mk` in the directory you changed, then test the program before `mk install`. `mk safeinstall` keeps the old binary as `_name`.
3. If you change a library, rebuild the library and then the programs that use it. If you change a header, do a clean rebuild of its users.
4. Run `./boot/test smoke -amd64`; before large changes are submitted, also `./boot/test build`.
5. Check `git status`: do not commit binaries, object files or logs.
6. Open a pull request. CodeQL analysis is configured in `.github/workflows/codeql.yml`.

## 6.3 Debugging

| Tool | Use |
|---|---|
| `print`, `fprint(2, ...)` | simplest method |
| `ps`, `ps -a` | process states and arguments |
| `acid <pid>` | source-level debugger (binary imported from the CD image) |
| `/proc/<pid>/` | `status`, `fd`, `ns`, `segment`, `args`, `text`, `mem`, `regs`, `ctl`, `note` |
| `ratrace` | trace system calls |
| `ktrace` | decode a kernel stack |
| `prof`, `tprof`, `kprof` | profiling |
| `ns` | inspect a name space |

A crashed process stays in the `Broken` state so you can examine it:

```rc
ps | grep Broken
acid 123
acid: stk()         # stack trace
acid: lstk()        # with local variables
```

For threaded programs, use the helpers from `sys/src/libthread/sched.acid` to inspect other threads. For kernel problems, read the serial console; `boot/test` keeps a log you can search afterwards.
