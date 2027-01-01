# 1. Introduction
## 1.1 What is this operating system?

PeteleOS is a small, single-user personal operating system derived from **Plan 9 from Bell Labs** through the 9legacy distribution. It is a trimmed *terminal* system.

| Property | PeteleOS |
|---|---|
| Users | one: `glenda` |
| Machine role | terminal only |
| User interface | the `rc` shell on a serial line or a text display |
| Primary architecture | amd64 (kernel `sys/src/9k`) |
| Secondary | arm64 (kernel `sys/src/9/bcm64`, Raspberry Pi 5 configuration `pi5`) |
| Headers only | riscv64 (not built by the test scripts) |
| File protocol | 9P2000 |

The repository you clone **is the root file system** of the running system. Under QEMU the guest mounts the host directory, so there is no disk image to rebuild: edit a file on the host and the guest sees it.

Git holds source code, scripts and configuration. It does not hold the amd64 binaries: `boot/getbin` imports them from the 9legacy CD image.

### What makes it different other OS?
- **Everything is a file tree.** Processes, devices, environment variables, the network and user services are files served by the kernel or by programs.
- **Name spaces are per process group.** Any user can rearrange what `/bin`, `/net` or `/dev` mean for a group of processes, without special privilege.
- **One protocol.** Local servers, remote servers and the QEMU host share all speak 9P.
- **No signals, no errno.** Processes receive *notes* (strings); failed calls set an *error string*.
- **Its own C.** A different dialect, different headers, compilers and build tool.

### Licensing
| Code | License |
|---|---|
| Original Plan 9 and 9legacy code | MIT | 
| New PeteleOS code | Blue Oak Model License 1.0.0 |

A file or directory may state otherwise (for example `sys/src/libsunrpc/COPYING`). Keep the license files and `NOTICE` even if other documentation is removed.

## 1.2 Design goals

The following goals are inferred from the code and configuration.

1. **Simplicity.** One user, one machine, one role. Code paths for CPU and auth servers are removed (`sys/src/9k/boot/bootauth.c`: "terminal only").
2. **Small, readable kernel.** Behaviour is selected by a short configuration file (`sys/src/9k/k10/k10f`).
3. **Uniform interfaces.** New functionality should be exposed as files served over 9P rather than as new system calls.
4. **Self-hosting.** The tree contains the compilers, linkers, `mk`, `rc` and libraries needed to build the system.
5. **Fast development loop.** Boot, build and test from the host with the scripts in `boot/`.

### Where to start in the code
| If you want to work on... | Start in |
|---|---|
| a command | `sys/src/cmd/<name>.c` or `sys/src/cmd/<name>/` |
| the shell | `sys/src/cmd/rc/`, `rc/lib/rcmain` |
| a library | `sys/src/lib<name>/`, header in `sys/include/` |
| the amd64 kernel | `sys/src/9k/port/` (portable), `sys/src/9k/k10/` (machine) |
| the network stack | `sys/src/9k/ip/`, `sys/src/cmd/ip/` |
| startup | `sys/src/9k/boot/`, `sys/src/cmd/init.c`, `rc/bin/termrc` |
| host tooling | `boot/`, `.github/workflows/` |
