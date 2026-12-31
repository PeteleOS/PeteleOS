# 2. Install and Run

## 2.1 Starting the terminal and CPU

### Host requirements
- `bash` and `qemu-system-x86_64`. KVM is used automatically when `/dev/kvm` is writable.
- [plan9port](https://github.com/9fans/plan9port), for `9660srv` and `9p` (used by `boot/getbin`).
- `curl` and `bunzip2` to download the CD image.
- `expect` for `boot/test`.

### Prepare the tree (once)
```sh
git clone https://github.com/PeteleOS/PeteleOS.git
cd PeteleOS
./boot/mkdirs     # create directories Git cannot store, and a blank nvram
./boot/getbin     # import amd64 binaries, libraries and kernels
```
`getbin` accepts an existing image (`./boot/getbin 9legacy.iso`). With `-linux` it mounts the image with `sudo mount -t 9p` instead of using the `9p` client.

It fills `amd64/bin`, `amd64/lib`, `amd64/9k*.elf`, `amd64/init` and `acme/bin/amd64`.

### Boot the terminal
```sh
./boot/qemu              # serial console, 4 CPUs, 4 GB of memory
./boot/qemu -smp 8       # eight CPUs
./boot/qemu -vga         # graphics window, 1920x1080
```
Quit with `Ctrl-a x`. The only options are `-amd64`, `-vga` and `-smp n`. To change the resolution or memory, edit `vgasize` or `mem` at the top of the script.

The script boots `amd64/9k10f.elf` with multiboot and provides:

| Item | Value |
|---|---|
| Root file system | the repository, over virtio-9p (mount tag `root`) |
| Network | virtio-net with QEMU user networking (slirp) |
| Kernel arguments | `nobootprompt=virtio9p sysname=9legacy-amd64 user=glenda factotumopts=-n` |
| Serial mode | adds `console=0 b115200` |
| Graphics mode | adds `monitor=vesa vgasize=... mouseport=ps2intellimouse` |

The export uses `security_model=none`: the guest writes real files in your checkout.

### About the "CPU"
In Plan 9 terminology a *CPU server* is a machine role. PeteleOS does not ship that role: the kernel configuration sets `cpuserver = 0`, so `init` starts in terminal mode. Processors are just the machine's cores (`-smp`, at most 32 in the amd64 kernel). Some scripts still contain `cpu` branches inherited from Plan 9; they are not a supported setup.

### Testing
```sh
./boot/test build           # boot, build amd64 and arm64 userland and kernels, then clean
./boot/test smoke -amd64    # compile and run usr/glenda/src/smoke/smoke.c
```
The serial log goes to `/tmp/9legacy-<task>-<pid>.log`, or to `$SERIAL` if set. The smoke test needs network access to `example.com`. CI (`.github/workflows/ci.yml`) runs both steps only when started manually.

## 2.2 Runtime environment and profile

### Startup scripts, in order
1. `init` builds the name space from `/lib/namespace` (section 3).
2. It runs `rc -c ". /rc/bin/termrc; home=/usr/$user; cd; . lib/profile"`.
3. `/rc/bin/termrc` sources `/rc/bin/termrc.local`, starts `ndb/cs`, sources `/cfg/$sysname/termrc` if present, configures IP, starts DNS and time synchronisation, partitions disks, starts USB.
4. `/usr/glenda/lib/profile` sets up the user environment.

### The user profile
The profile adds `$home/bin/rc` and `$home/bin/$cputype` to `/bin`, binds `$home/tmp` onto `/tmp` (starting `ramfs` if `/tmp` is not writable), and, for the `terminal` service, sets the `term% ` prompt.

### Environment variables
Environment variables are files in `/env`. Important ones:

| Variable | Meaning |
|---|---|
| `cputype` | architecture of the running machine |
| `objtype` | architecture to build for (starts equal to `cputype`) |
| `service` | `terminal` here |
| `user`, `sysname` | user and machine names |
| `home` | home directory |
| `timezone` | copied from `/adm/timezone/local` (US Eastern by default) |

### Where to customise
| Change | File |
|---|---|
| Your shell setup | `usr/glenda/lib/profile` |
| Your scripts | `usr/glenda/bin/rc/` |
| Machine-wide startup | `rc/bin/termrc.local` |
| Per-machine settings | `cfg/$sysname/termrc`, `cfg/$sysname/namespace` (see `cfg/example`) |
| Network database | `lib/ndb/local` |

The shell is `rc`; its own startup script is `rc/lib/rcmain`. Note that `rc` variables are lists (`$#x` is the length, `~` matches a pattern) and quoting uses single quotes only.
