# 3. Architecture and Concepts

Sources: `sys/src/9k/`, `lib/namespace`, `sys/src/libauth/newns.c`, `sys/src/lib9p/`.

## 3.1 System model: terminal, CPU, file system

```
+------------------------------ machine -------------------------------+
| user space: rc | commands | 9P file servers (ramfs, factotum, ...)   |
|----------------------------- system calls ---------------------------|
| kernel: processes, scheduler, memory, notes                          |
|         name space (mount table) --> device drivers (#c #p #e ...)   |
|                                  --> mount driver (#M) --> 9P        |
|         IP stack (#I), Ethernet (#l), virtio-9p (#9)                 |
+-----------------------------------|----------------------------------+
                                    | 9P over a virtqueue
                          host directory = this repository
```

- **Terminal:** the machine you sit at. It runs all your processes.
- **CPU:** the processors of that machine. There is no separate CPU server.
- **File system:** whatever 9P server is mounted as root. With QEMU it is the host directory. `sys/src/cmd/fossil` and `venti` provide disk-based file servers but are not used by the default boot.

### Kernel layout
| Directory | Contents |
|---|---|
| `sys/src/9k/port/` | portable code: processes (`proc.c`), system calls (`sys*.c`), name resolution (`chan.c`), mount driver (`devmnt.c`), devices (`dev*.c`), faults, pages, segments |
| `sys/src/9k/k10/` | amd64: boot entry (`l32p.s`, `multiboot.c`), `main.c`, traps, system call entry, MMU, APIC, PCI, drivers |
| `sys/src/9k/ip/` | TCP, UDP, IP, ICMP |
| `sys/src/9k/boot/` | the first user program |
| `sys/src/9k/mk/` | scripts that generate tables from the configuration |
| `sys/src/9/` | the other kernel tree, used for arm64 |

The amd64 and arm64 kernels are **separate trees**. A fix in `sys/src/9k/port` often needs a matching fix in `sys/src/9/port`.

### Kernel configuration (`sys/src/9k/k10/k10f`)
A configuration lists, by section: devices (`dev`), disk drivers (`sd`), serial drivers (`uart`), video (`vga`), protocols (`ip`), network links (`link`), machine and portable object files (`amd64`, `port`), boot methods (`boot`: `tcp`, `local`, `virtio9p`), files embedded in the kernel (`rootdir`: `boot`, `factotum`, `ipconfig`, `fossil`, `nvram`), constants (`conf`: `cpuserver = 0`), debug flags and libraries.

### Kernel devices
Each device is a small file server inside the kernel, named `#` plus a character.

| Name | Device | Name | Device |
|---|---|---|---|
| `#/` | root skeleton | `#p` | processes |
| `#c` | console, time, ids | `#e` | environment |
| `#s` | service registry `/srv` | `#d` | file descriptors |
| `#\|` | pipes | `#M` | mount driver (internal) |
| `#I` | IP stack | `#l` | Ethernet |
| `#9` | virtio 9P | `#S` | storage |
| `#P` | architecture (ports, CPU) | `#r` | real-time clock |
| `#i` | draw (graphics) | `#v` | VGA |
| `#m` | mouse | `#κ` | keyboard map |
| `#t` | serial ports | `#K` | kernel profiling |
| `#D` | SSL | `#a` | TLS |
| `#¤` | capabilities | `#α` | ACPI |

Other devices exist in the source (`#æ` AoE, `#σ` ptrace, `#T` trace, `#w` watchdog, `#ε` performance counters) and are available only if the configuration includes them.

## 3.2 Name space and directory structure

A **name space** maps path names to files. It belongs to a *process group* and consists of the root channel plus a **mount table** (`Pgrp`). Children share it unless they ask for a copy.

### How a path is resolved (`namec` and `walk` in `chan.c`)
1. A name starts at `/`, at the current directory, or, if it begins with `#`, at a device root (no mount table).
2. The kernel walks element by element, sending up to 16 elements per request.
3. At each point where something is mounted, it switches to the mounted channel.
4. In a union, if the first member does not have the name, the others are tried in order.

### The initial name space (`/lib/namespace`)
| Lines | Effect |
|---|---|
| `mount -aC #s/boot /root $rootspec` | mount the root server, cached |
| `bind -a $rootdir /` and `bind -c $rootdir/mnt /mnt` | expose it at `/` |
| `bind #c /dev`, `bind #d /fd`, `bind -c #e /env`, `bind #p /proc`, `bind -c #s /srv` | core devices |
| `bind -a #¤ /dev`, `#S`, `#κ`, `#u`, `bind -b #k`, `#P` | more devices (a missing one is ignored) |
| `mount -a /srv/slashn /n`, `mount -a /srv/factotum /mnt` | on-demand mount points, keys |
| `bind /$cputype/bin /bin`, `bind -a /rc/bin /bin` | commands |
| `bind -a #l /net`, `bind -a #I /net`, mounts of `cs`, `dns`, `net`, `ssh` | network |
| `mount /srv/usb /n/usb` | USB |
| `bind -c /usr/$user/tmp /tmp`, `cd /usr/$user` | private scratch and home |
| `. /lib/namespace.local`, `. /lib/namespace.$sysname`, `. /cfg/$sysname/namespace` | local additions |

`newns` (`libauth/newns.c`) interprets this file. It is **not** an `rc` script: it supports only `bind`, `mount`, `unmount`, `import`, `cd`, `clear` and `.`, with `$variable` expansion and single quotes. Failed lines are silently ignored.

### Directory structure
| Path | Contents |
|---|---|
| `/bin` | union of native binaries, scripts, and your own |
| `/dev` | union of device files |
| `/env` | environment |
| `/proc/<pid>` | processes |
| `/srv` | posted file descriptors |
| `/net` | network |
| `/fd` | open descriptors |
| `/mnt` | mount points for services (`factotum`, `plumb`, ...) |
| `/n` | mount points for file trees |
| `/tmp` | per-user temporary files |
| `/usr/glenda` | home |
| `/lib` | system data, name space, network database |
| `/adm` | users, time zone |
| `/rc` | scripts |
| `/sys` | sources, headers, libraries, logs |
| `/$objtype` | per-architecture binaries, libraries, headers |

## 3.3 Mounting and working with the name space

| Operation | Command | System call |
|---|---|---|
| alias a file or directory | `bind [-abc] new old` | `bind(name, old, flag)` |
| attach a 9P service | `mount [-abcC] servefd old [spec]` | `mount(fd, afd, old, flag, aname)` |
| remove | `unmount [new] old` | `unmount(name, old)` |

| Flag | Option | Meaning |
|---|---|---|
| `MREPL` (0) | none | replace |
| `MBEFORE` | `-b` | add at the front of a union |
| `MAFTER` | `-a` | add at the end of a union |
| `MCREATE` | `-c` | new files may be created in this member |
| `MCACHE` | `-C` | cache file data |

Rules enforced by `cmount`:
- a file can only replace a file, a directory only a directory;
- unions are allowed only on directories;
- creation in a union goes to the first member bound with `-c`; if there is none, creation fails ("mounted directory forbids creation").

### Examples
```rc
rfork n                          # private copy of the name space
bind -b $home/test/bin /bin      # try your own versions first
bind /dev/null /dev/cons         # redirect one file
ns                               # print the recipe for this name space
unmount $home/test/bin /bin
```
Always `rfork n` before experiments so other windows of your session are not affected.

### Sandboxing
`rfork(RFNOMNT)` sets a flag on the process group after which device attaches by `#` name are refused, except `#|`, `#d`, `#e`, `#c` and `#p`. The mount device `#M` can never be attached by name.

## 3.4 File services and how to connect

A **file server** reads 9P requests from one file descriptor and writes replies. A client turns that descriptor into part of its name space with `mount`. `/srv` lets unrelated processes find the descriptor: writing a descriptor number to a new file in `/srv` *posts* it.

```rc
ramfs -S scratch                 # post /srv/scratch
mount -c /srv/scratch /n/scratch # use it
echo hi >/n/scratch/a
unmount /n/scratch
rm /srv/scratch                  # remove the posting
```

| Program | Serves |
|---|---|
| `ramfs` | memory files (`-m mtpt`, `-S name`, `-u` unlimited) |
| `mntgen` | empty mount points on demand |
| `dossrv`, `9660srv`, `ext2srv` | FAT, ISO 9660, ext2 |
| `tapefs`, `vacfs`, `paqfs` | archives |
| `srvfs` | export a directory through `/srv` |
| `factotum` | authentication keys under `/mnt/factotum` |
| `ndb/cs`, `ndb/dns` | name translation under `/net` |
| `fossil` | a disk file system |

### Connecting to remote servers
```rc
srv tcp!host!564 name       # dial and post /srv/name
mount /srv/name /n/name
9fs 9legacy                 # shortcut: dial sources.9legacy.org, post and mount
```
Dial strings have the form `net!host!service` (`netmkaddr` adds defaults). Connections can be protected with `tlsclient`/`tlssrv`.

### Writing a file server with `lib9p`
`sys/include/9p.h`, `sys/src/lib9p/`. Fill in a `Srv` with callbacks and let the library handle fids and protocol checks.

| Callback | Called for |
|---|---|
| `attach`, `auth` | new client |
| `walk1`, `clone`, `walk` | path traversal (not needed with a `Tree`) |
| `open`, `create`, `remove` | file lifecycle |
| `read`, `write` | data |
| `stat`, `wstat` | metadata |
| `flush` | cancel |
| `destroyfid`, `destroyreq`, `end` | cleanup |

Every request must be answered exactly once with `respond(r, nil)` or `respond(r, "error text")` (the library asserts this).

A minimal in-memory server, following `sys/src/lib9p/ramfs.c`:
```c
#include <u.h>
#include <libc.h>
#include <fcall.h>
#include <thread.h>
#include <9p.h>

static char msg[] = "hello\n";

static void
fsread(Req *r)
{
	readstr(r, msg);
	respond(r, nil);
}

Srv fs = {
	.read=	fsread,
};

void
main(void)
{
	fs.tree = alloctree(nil, nil, DMDIR|0555, nil);
	createfile(fs.tree->root, "hello", nil, 0444, nil);
	postmountsrv(&fs, nil, "/n/hello", MREPL);
	exits(nil);
}
```
`postmountsrv` creates a pipe, optionally posts it, starts the server in a child with a private name space, and mounts it. Run with `chatty9p++` to print every message.

## 3.5 Terminology and meaning of directories

| Term | Meaning |
|---|---|
| 9P, 9P2000 | the file protocol |
| fid | client-chosen number naming a file on one connection |
| tag | number matching a reply to its request |
| qid | server's identity for a file: `path`, `vers`, `type` |
| Chan | kernel object for a file reference |
| Mnt, Mhead, Mount | kernel mount connection, mount point, union member |
| Proc | kernel process structure |
| Pgrp, Fgrp, Egrp, Rgrp | shareable groups: name space, descriptors, environment, rendezvous |
| note, note group | asynchronous string message; set of processes receiving it together |
| segment | a region of a process's memory: stack, text, data, bss, shared |
| eve / host owner | the user who owns the machine (`glenda`) |
| device | kernel file server named `#x` |
| union | several directories at one name |

### Repository map
| Path | Meaning |
|---|---|
| `boot/` | host-side bash scripts; not part of the guest |
| `.github/workflows/` | manual CI and CodeQL |
| `sys/include/` | portable headers |
| `$objtype/include/` | machine headers (`u.h`, `ureg.h`) |
| `$objtype/mkfile` | names of compiler, assembler, linker |
| `$objtype/bin`, `lib` | build output and imported binaries |
| `sys/src/cmd/` | command sources |
| `sys/src/lib*/` | library sources |
| `sys/lib/` | data used by programs |
| `lib/` | name space files, network database, Unicode data |
| `rc/bin/`, `rc/lib/rcmain` | scripts and shell startup |
| `adm/users` | user and group list (`id:name:leader:members`) |
| `cfg/` | per-machine configuration |
| `cron/` | per-user cron tables |
| `usr/glenda/` | home, including the smoke test and test scripts |
