# 3. Architecture and Concepts

## 3.1 System model: terminal, CPU, file system

```
 +------------------------ guest ------------------------+
 |  rc, commands, user file servers      (user space)    |
 |  ------------------- system calls ------------------- |
 |  kernel: processes, memory, name spaces, devices, IP  |
 |          mount driver (turns file operations into 9P) |
 +------------------------------|------------------------+
                                | 9P over virtio
                    host directory = the repository
```

- The **terminal** is the machine you work at. It runs your shell and programs.
- The **CPU** server role of classic Plan 9 is not part of PeteleOS.
- The **file system** is whatever answers 9P at the root. Under QEMU it is the host directory. The fossil file server is also in the source (`sys/src/cmd/fossil`) for disk installs.

The amd64 kernel is configured by `sys/src/9k/k10/k10f`, which lists devices, network drivers, boot methods (`tcp`, `local`, `virtio9p`) and files embedded in the kernel (`boot`, `factotum`, `ipconfig`, `fossil`, `nvram`).

## 3.2 Name space and directory layout

A **name space** is the tree of names a process group sees. It is assembled at run time from kernel devices and file servers, and it can differ between processes.

`init` builds the initial one from `/lib/namespace`:

| Step | Effect |
|---|---|
| `mount -aC #s/boot /root` | mount the root file server |
| `bind -a $rootdir /` | make its contents visible at `/` |
| `bind #c /dev`, `#d /fd`, `#e /env`, `#p /proc`, `#s /srv` | attach kernel devices |
| `bind /$cputype/bin /bin`, `bind -a /rc/bin /bin` | `/bin` is a union of native programs and scripts |
| `bind -a #l /net`, `#I /net`, mounts of `cs`, `dns` | network tree |
| `bind -c /usr/$user/tmp /tmp` | private `/tmp` |

It then reads `/lib/namespace.local`, `/lib/namespace.$sysname` and `/cfg/$sysname/namespace`.

There is no `$PATH` search over many directories in the usual sense: programs are collected into `/bin` by binding.

## 3.3 Mounting and manipulating the name space

Three operations (system calls, and commands of the same names):

- `bind new old` makes an existing file or directory `new` appear at `old`.
- `mount servefd old` attaches a 9P service (for example `/srv/name`) at `old`.
- `unmount [new] old` removes a binding or mount.

Flags:

| Call flag | Command option | Meaning |
|---|---|---|
| `MREPL` | (default) | replace what is at `old` |
| `MBEFORE` | `-b` | add to a union directory, searched first |
| `MAFTER` | `-a` | add to a union directory, searched last |
| `MCREATE` | `-c` | allow file creation in this element |
| `MCACHE` | `-C` | cache data |

A **union directory** shows several directories as one. A lookup takes the first match. A new file is created in the first element that has `MCREATE`.

Name space changes affect every process sharing the group. To experiment safely, fork a private copy first: `rfork n` in `rc`, or `rfork(RFNAMEG)` in C. Inspect with `ns`.

```rc
rfork n
bind -b $home/mybin /bin      # only this shell and its children see it
ns | grep /bin
```

`RFNOMNT` forbids further mounts and device attaches, which is useful for sandboxing.

## 3.4 File services and how to connect

A file service is a program (or kernel device) that answers 9P. To publish one, it posts a file descriptor in `/srv`. Clients mount that entry.

```rc
ramfs -S mem                 # serve and post /srv/mem
mount -c /srv/mem /n/mem     # attach it (mntgen provides /n/mem)
```

Common helpers:

| Tool | Purpose |
|---|---|
| `srv tcp!host!port name` | dial a remote server and post it in `/srv` |
| `9fs name` | dial and mount well-known services |
| `mount`, `unmount` | attach and detach |
| `ramfs`, `dossrv`, `9660srv`, `ext2srv`, `vacfs`, `tapefs` | serve memory or other formats as files |
| `mntgen` | creates mount points on demand (`/n`) |
| `factotum` | holds authentication keys (run with `-n`, without secstore) |

To write your own server, use `lib9p` (`/sys/include/9p.h`): fill in the callbacks of a `Srv` (`attach`, `walk1`, `open`, `read`, `write`, `stat`, ...), answer each request with `respond(req, nil)` or `respond(req, errorstring)`, and call `postmountsrv()` (or `threadpostmountsrv()` in threaded programs). See `sys/src/lib9p/ramfs.c`.

## 3.5 Terminology and directory meanings

### Terms
| Term | Meaning |
|---|---|
| 9P / 9P2000 | the file protocol |
| fid | client's handle for a file within a 9P connection |
| qid | server's unique identity for a file (type, version, path) |
| channel (`Chan`) | kernel object for an open file or location |
| device (`#x`) | kernel file tree named by a sharp sign and a letter |
| note | asynchronous message to a process, a string |
| note group | processes that receive a group note together |
| union | several directories bound at one point |
| `glenda` | the single user (also the host owner) |

### Repository layout
| Path | Contents |
|---|---|
| `amd64/`, `arm64/`, `riscv64/` | per-architecture `mkfile`, headers, and (after build or import) `bin`, `lib` |
| `sys/include/` | portable headers |
| `sys/src/9k/` | amd64 kernel: `port/`, `k10/`, `ip/`, `boot/` |
| `sys/src/9/` | kernel for arm64: `port/`, `bcm64/`, `ip/`, `boot/` |
| `sys/src/cmd/` | commands |
| `sys/src/lib*/` | libraries |
| `sys/lib/`, `lib/` | system data, `namespace`, `ndb` |
| `rc/bin/`, `rc/lib/` | shell scripts and `rcmain` |
| `adm/` | users (`adm/users`), time zone |
| `cfg/` | per-machine configuration |
| `cron/` | per-user cron tables |
| `usr/glenda/` | home directory |
| `boot/` | host-side scripts (bash), not part of the guest OS |

Directories such as `/mnt`, `/n`, `/srv`, `/proc`, `/env`, `/fd` and `/tmp` are mount points.

`riscv64` has headers and build rules, but it is not built by the test scripts and cannot be booted here.
