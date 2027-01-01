# 2. Install and Run

Sources: `boot/mkdirs`, `boot/getbin`, `boot/qemu`, `boot/test`, `sys/src/cmd/init.c`, `rc/bin/termrc`, `usr/glenda/lib/profile`.

## 2.1 Starting the terminal and CPU

### Host requirements
| Tool | Needed by |
|---|---|
| `bash` | all scripts in `boot/` |
| `qemu-system-x86_64` | `boot/qemu` |
| [plan9port](https://github.com/9fans/plan9port) (`9660srv`, `9p`) | `boot/getbin` |
| `curl`, `bunzip2` | `boot/getbin` when downloading the image |
| `expect` | `boot/test` |
| `sudo` | only `boot/getbin -linux` |

The CI job on Ubuntu installs `qemu-system-x86 expect curl bzip2 build-essential libx11-dev libxext-dev libxt-dev libfontconfig1-dev`; the X11 and font packages are for building plan9port.

### Step 1: clone
```sh
git clone https://github.com/PeteleOS/PeteleOS.git
cd PeteleOS
```

### Step 2: create the directory skeleton
```sh
./boot/mkdirs
```
Git cannot store empty directories. The script creates binary directories for each architecture, mount points under `mnt/` and `n/`, spool and log directories, `tmp/`, and `usr/glenda/tmp`. It also creates a 512-byte zero file `sys/src/9k/root/nvram` if missing, which the kernel build embeds.

### Step 3: import binaries
```sh
./boot/getbin                  # download the 9legacy image and import
./boot/getbin 9legacy.iso      # use a local image
./boot/getbin -linux           # mount with the Linux 9p client (needs sudo)
```
What it does:
1. downloads `http://9legacy.org/download/9legacy.iso.bz2` unless an image is given;
2. serves the ISO with `9660srv` in a temporary plan9port name space;
3. copies `amd64/bin`, `amd64/lib`, `amd64/9k*.elf`, `amd64/init` and `acme/bin/amd64`, converting Plan 9 permission strings to Unix modes;
4. on exit, unmounts, runs `killall 9660srv` and removes the temporary directory.

The download is over plain HTTP and the script does not verify a checksum. Use a local image you trust if that matters to you.

### Step 4: boot
```sh
./boot/qemu                 # serial console in this terminal
./boot/qemu -smp 8          # 8 processors
./boot/qemu -vga            # graphics window
```
| Option | Effect |
|---|---|
| `-amd64` | the default and only architecture |
| `-smp n` | number of processors (default 4; the kernel supports up to 32) |
| `-vga` | standard VGA window instead of `-display none` |

Settings at the top of the script: `mem=4G`, `smp=4`, `mac=52:54:00:12:34:56`, `vgasize=1920x1080x32`. KVM is enabled when `/dev/kvm` is writable.

Press `Ctrl-a x` to quit QEMU.

### What the script passes to the machine
- **Kernel:** `-kernel amd64/9k10f.elf` (multiboot).
- **Root:** `-fsdev local,path=$PWD,security_model=none` with device `virtio-9p-pci`, mount tag `root`.
- **Network:** `virtio-net-pci` with user-mode (slirp) networking.
- **Command line:**

| Argument | Read by | Meaning |
|---|---|---|
| `nobootprompt=virtio9p` | `boot` | root file system method, do not ask |
| `sysname=9legacy-amd64` | system | machine name |
| `user=glenda` | system | host owner |
| `factotumopts=-n` | `boot` | run factotum without secstore |
| `console=0 b115200` | kernel | serial console (non-VGA) |
| `monitor=vesa vgasize=... mouseport=ps2intellimouse` | `termrc` | graphics (VGA) |

Because of `security_model=none`, the guest creates and modifies real files in your checkout. Commit before experiments.

### The terminal and the CPU
In Plan 9, *terminal* and *CPU server* are machine roles. PeteleOS has only the terminal: `k10f` sets `cpuserver = 0`, the kernel sets `$service` to `terminal`, and `boot` runs `init -t`. You do not start a CPU server. Physical processors are started by the kernel itself (`sipi()` in `sys/src/9k/k10/main.c`); choose how many with `-smp`. Code paths for `service=cpu` in `init.c`, `rcmain` and the profile are inherited and unsupported.

### A first session
```rc
term% cat /dev/user
glenda
term% echo $cputype $service
amd64 terminal
term% ls /proc | wc -l
term% ns | sed 10q
```

### Automated testing
```sh
./boot/test build           # build both userlands and kernels, then clean
./boot/test smoke -amd64    # compile and run the smoke program
```
`boot/test` runs `boot/qemu` under `expect`, waits for a `% ` prompt, types the guest command and waits for `BUILD-OK`/`SMOKE-OK` or `...-FAIL`.

| Task | Guest script | Timeout |
|---|---|---|
| `build` | `/usr/glenda/bin/rc/buildall` | 5400 s |
| `smoke` | `/usr/glenda/bin/rc/smoke` | 600 s |

The serial log is `/tmp/9legacy-<task>-<pid>.log`, or `$SERIAL`. On failure the last 40 lines are printed. The smoke program (`usr/glenda/src/smoke/smoke.c`) checks compiler output, the allocator, processes, pipes, the file system and the network (it dials `example.com:80`, so it needs Internet access).

## 2.2 Runtime environment and profile

### Startup chain
```
kernel -> /boot/boot -> /amd64/init -t -> rc
   rc -c ". /rc/bin/termrc; home=/usr/$user; cd; . lib/profile"
```
If that shell exits, `init` prints the exit status and starts a plain `/bin/rc`.

### What `init` sets before the shell
1. priority 10 for itself;
2. `$objtype` = `$cputype`, `$service`, `$timezone` (from `/adm/timezone/local`);
3. the name space from `/lib/namespace`, which also sets `$user` and `$home`.

### What `termrc` does (`rc/bin/termrc`)
In order:
1. sets `TIMESYNCARGS`, `NDBFILE=/lib/ndb/local`;
2. starts `mntgen` for `/n`;
3. sets `NPROC` from `/dev/sysstat` (parallel jobs for `mk`);
4. binds optional devices into `/dev`;
5. partitions disks (`diskparts`) and enables a swap partition if present;
6. sources `/rc/bin/termrc.local`;
7. starts `ndb/cs`; if the system has no name, uses `gnot`;
8. sources `/cfg/$sysname/termrc` if present;
9. runs `ip/ipconfig` when the network is not yet configured, then `ndb/dns -r`;
10. starts `9aux/timesync`, adds the loopback interface;
11. sets up mouse and VGA if present, starts USB (`usbstart`) and APM;
12. marks essential daemons with `dontkill`.

### The user profile (`usr/glenda/lib/profile`)
```rc
bind -a $home/bin/rc /bin        # your scripts
bind -a $home/bin/$cputype /bin  # your binaries
bind -c tmp /tmp                 # private /tmp
```
If `/tmp` is not writable it starts `ramfs`. It redefines `cd` as the builtin, and for `service=terminal` sets `prompt=('term% ' '	')`.

### Environment variables
Each variable is a file in `/env`. An `rc` list is stored as NUL-separated strings.

| Variable | Set by | Meaning |
|---|---|---|
| `cputype` | kernel | running architecture |
| `objtype` | `init` | target architecture for builds |
| `service` | kernel/`init` | `terminal` |
| `terminal` | kernel | architecture and kernel configuration |
| `user`, `home` | `newns` | user name and home directory |
| `sysname` | boot arguments | machine name |
| `timezone` | `init` | time zone table |
| `status` | `rc` | exit status of the last command |
| `path` | `rcmain` | command search list (`. /bin` by default) |
| `NPROC` | `termrc` | build parallelism |

A kernel command-line `name=value` pair also appears in `/env`.

### Customising
| Goal | Edit |
|---|---|
| Aliases, prompt, personal binds | `usr/glenda/lib/profile` |
| Personal scripts / programs | `usr/glenda/bin/rc/`, `usr/glenda/bin/amd64/` |
| Machine-wide startup | `rc/bin/termrc.local` |
| One machine only | `cfg/<sysname>/termrc`, `cfg/<sysname>/namespace` (examples in `cfg/example`) |
| Name space for everyone | `lib/namespace`, or create `lib/namespace.local` |
| Network database | `lib/ndb/local`, `lib/ndb/common` |
| Time zone | copy a table into `adm/timezone/local` |

A mistake in `lib/namespace` or `termrc` can leave the system without a usable shell. Because the files are on the host, you can simply revert them there.

### `rc` essentials
| Syntax | Meaning |
|---|---|
| `x=(a b c)` | variables are lists |
| `$#x`, `$x(2)`, `$"x` | length, element, joined string |
| `'it''s'` | only single quotes; double a quote to include it |
| `` `{cmd} `` | command substitution |
| `a ^ b` | concatenation |
| `if(cmd) ...; if not ...` | conditional and else |
| `for(i in $list) ...`, `while(cmd) ...` | loops |
| `switch($x){ case pat ... }`, `~ $x pat*` | matching |
| `fn name { ... }` | function |
| `>[2]file`, `>[1=2]`, `\|[2]` | descriptor redirection |
| `@{ ... }` | run in a subshell |

Builtins (`sys/src/cmd/rc/plan9.c`): `cd`, `whatis`, `eval`, `exec`, `exit`, `shift`, `wait`, `.`, `finit`, `flag`, `rfork`.
