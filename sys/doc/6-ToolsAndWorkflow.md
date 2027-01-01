# 6. Tools and Workflow

Sources: `$objtype/mkfile`, `sys/src/mkfile`, `sys/src/cmd/mk{one,many,lib,syslib}`, `sys/src/cmd/cc`, `sys/src/cmd/6l`, `sys/src/cmd/mk`.

## 6.1 Compiler and linker

| objtype | Compiler | Assembler | Linker | Object | Default output |
|---|---|---|---|---|---|
| amd64 | `6c` | `6a` | `6l` | `.6` | `6.out` |
| arm64 | `7c` | `7a` | `7l` | `.7` | `7.out` |
| riscv64 | `jc` | `ja` | `jl` | `.j` | `j.out` |

`jc`, `ja` and `jl` are named by `riscv64/mkfile`, but their sources are not under `sys/src/cmd`.

```rc
6c -FVw hello.c
6l -o hello hello.6
./hello
```

### Compiler options
| Option | Effect |
|---|---|
| `-o file` | output name |
| `-D name[=value]` | define a macro |
| `-I dir` | add an include directory |
| `-w` | enable warnings |
| `-F` | check print formats (`#pragma varargck`) |
| `-V` | stricter checks on `void*` conversions |
| `-N` | do not optimise registers |
| `-S` | print assembly |
| `-a` | emit `acid` type definitions |

Code in the tree is normally compiled with `-FVw`. Keep new code free of warnings.

The compiler front end is shared (`sys/src/cmd/cc`); each architecture adds a back end (`6c`, `7c`). The linker performs final instruction selection, follows `#pragma lib` directives recorded in objects, and writes a.out by default (`-H5` produces ELF, used for the multiboot kernel). Useful linker options: `-o`, `-L dir`, `-T` text address, `-E` entry, `-R` rounding.

Related tools: `ar` (archives), `nm` (symbols), `size`, `strip`.

## 6.2 Automated builds

`mk` reads a `mkfile` made of variable assignments and rules:

```
target: prerequisites
	recipe run by rc
```

| Feature | Meaning |
|---|---|
| `<file`, `<|command` | include a file / output of a command |
| `%`, `&` | pattern rules (`$stem`) |
| `$target`, `$prereq`, `$newprereq` | rule variables |
| `:V:` | virtual target |
| `:Q:` | do not echo the recipe |
| `:N:` | no recipe is not an error |
| `:R:` | regular expression rule |
| `$NPROC` | parallel jobs |

Options: `-a` rebuild everything, `-n` print only, `-k` continue after errors, `-e` explain, `-f file`, `-t` touch, `-w file` pretend it changed.

### Templates
One program (`mkone`):
```
</$objtype/mkfile

TARG=hello
OFILES=hello.$O
HFILES=
BIN=/$objtype/bin

</sys/src/cmd/mkone
```
Several programs (`mkmany`): `TARG=a b c`; each `x` is linked from `x.$O` plus shared `$OFILES`.

A library (`mksyslib`):
```
</$objtype/mkfile

LIB=/$objtype/lib/libfoo.a
OFILES=a.$O b.$O
HFILES=/sys/include/foo.h

</sys/src/cmd/mksyslib

UPDATE=mkfile $HFILES ${OFILES:%.$O=%.c}
```

| Target | Effect |
|---|---|
| `all` (default) | build |
| `install` | copy to `$BIN` |
| `installall` | install for every architecture in `$CPUS` |
| `safeinstall` | keep the previous binary as `_name` |
| `clean`, `nuke` | remove objects / more |
| `name.install` (mkmany) | one program |

### The whole system
```rc
cd /sys/src
mk install          # all libraries, then commands
mk clean
mk libs             # rebuild and install libraries only
mk release          # nuke, delete libraries, rebuild everything
```
`mk release` removes `/$objtype/lib/*.a`; do not use it casually.

In `sys/src/mkfile`, `LIBS` lists the library directories and `CMDS=cmd`. In `sys/src/cmd/mkfile`:
- every `*.c` or `*.y` file in the directory is a command (`TARG` is computed);
- every subdirectory is built, except names matching `NOMK`: `unix`, `jtagfs`, `old`, and the APE-based `awk`, `compress`, `eqn`, `troff`, whose imported binaries are used instead.

So a new command needs only a new file or directory with a `mkfile`. A new library must be added to `LIBS`.

Cross-build by setting `objtype`: `objtype=arm64 mk`.

### Kernels
```rc
cd /sys/src/9k/k10
mk 'CONF=k10f'                 # 9k10f and 9k10f.elf
cp 9k10f 9k10f.elf /amd64/
cd /sys/src/9/bcm64
objtype=arm64 mk 'CONF=pi5'
```
The default `CONF` of the k10 mkfile is `k10cpu`, so always pass `CONF=k10f`. The kernel embeds `/amd64/bin/auth/factotum`, `ip/ipconfig` and `fossil/fossil`: install those first if you changed them. Keep a copy of the working `amd64/9k10f.elf`; restore it from the host if the new one does not boot.

`usr/glenda/bin/rc/buildall` installs both architectures, builds both kernels and then cleans.

### Contribution workflow
1. Create a branch on the host.
2. Edit on the host or in the guest.
3. Build in the guest: `mk` in the changed directory, run `./6.out` or `./6.name`, then `mk install`.
4. Library change: install the library, then rebuild its users. Header change: `mk clean` in users first (dependencies on headers are only those listed in `HFILES`).
5. Kernel change: build, copy, reboot; check `sys/src/9` for the same defect.
6. Run `./boot/test smoke -amd64`; for shared code, also `./boot/test build`.
7. `git status` on the host: commit no binaries, objects or logs.
8. Write a commit message saying what was wrong and why the fix is right. For error-path changes, state who owns each resource.
9. Open a pull request.

Both GitHub workflows (`ci.yml`, `codeql.yml`) run only by manual dispatch, so test locally.

### Review checklist
- [ ] Every system call and allocation result checked
- [ ] All paths release descriptors, memory and locks
- [ ] Kernel: `waserror`/`poperror` balanced
- [ ] Lengths and offsets from users or the network bounded, no integer overflow
- [ ] No `sprint` or `strcpy` into fixed buffers with untrusted data
- [ ] Builds cleanly with `-FVw` on amd64 and arm64
- [ ] Documentation in `sys/doc` updated

## 6.3 Debugging

### Look first
```rc
ps              # user, pid, times, size, state, name
ps -a           # with arguments
ns <pid>        # name space of a process
cat /proc/<pid>/fd
```

### `/proc/<pid>`
| File | Contents |
|---|---|
| `status` | name, user, state, times, memory, priorities |
| `args` | command line |
| `fd`, `ns`, `segment` | descriptors, name space, memory segments |
| `text`, `mem`, `regs`, `fpregs`, `kregs` | for debuggers |
| `ctl` | commands |
| `note`, `notepg`, `noteid` | notes |
| `wait` | child exit records |
| `syscall` | trace of the current system call |
| `profile` | profiling data |

`ctl` accepts: `stop`, `start`, `waitstop`, `startstop`, `startsyscall`, `kill`, `hang`, `nohang`, `pri n`, `fixedpri n`, `wired n`, `noswap`, `private`, `profile`, `close fd`, `closefiles`, `trace`, and the real-time commands `period`, `deadline`, `cost`, `sporadic`, `deadlinenotes`, `admit`, `extra`, `expel`, `event`.

### Tools
| Tool | Purpose | Source in tree |
|---|---|---|
| `acid` | debugger | no, imported binary |
| `ratrace -c cmd args` or `ratrace pid` | system call trace | yes |
| `ktrace` | kernel stack trace | yes |
| `prof`, `tprof`, `kprof` | profiling | yes |
| `trace` | graphical scheduling viewer (needs `-vga`) | yes |
| `9aux/acidleak` | find memory leaks with acid | yes |

### Debugging a crash
A faulting program stays `Broken`:
```rc
ps | grep Broken
acid 123
acid: stk()          # call stack
acid: lstk()         # with locals
acid: src(*PC)       # source location
```
`sys: trap: fault read addr=0x0 pc=...` means a nil pointer read at that program counter. For a running program use `hang` or start it under acid, then set breakpoints with `bpset(main)` and `cont()`.

Threaded programs: load `sys/src/libthread/sched.acid` to inspect threads. Memory allocator: `sys/src/libc/port/pool.acid`, `malloc.acid`.

### File servers
Run `lib9p` servers with `-D` (as `lib9p/ramfs` does) or set `chatty9p` to print every message. Pipe server errors to a file, because a mounted server that dies leaves "i/o on hungup channel".

### Kernel
- Read the serial console; `boot/test` saves it.
- A `panic:` line gives the reason. Record the `pc` values and resolve them with `acid 9k10f` and `src(address)`.
- Debug print flags are listed under `dbgflg` in `k10f`.
- Add `print` statements and rebuild; a boot cycle is short.
- Set `debugboot` to make `boot` verbose, `debugfactotum` for factotum.
