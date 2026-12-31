# 1. Introduction

Read these documents in order: [1](1-Introduction.md) · [2](2-InstallAndRun.md) · [3](3-ArchitectureAndConcepts.md) · [4](4-OperationFlow.md) · [5](5-ProgrammingInterface.md) · [6](6-ToolsAndWorkflow.md) · [7](7-Troubleshooting.md)

## 1.1 What is this operating system?

PeteleOS is a small, single-user personal operating system derived from Plan 9 from Bell Labs (through the 9legacy distribution). It is a trimmed **terminal** system:

- The main target is **amd64**, using the kernel in `sys/src/9k`. It boots under QEMU.
- An **arm64** userland and a Raspberry Pi 5 kernel (`sys/src/9/bcm64`, configuration `pi5`) are also built.
- There is one user, `glenda`.
- There is no CPU server, no authentication server, no window system (rio) and no APE (the POSIX compatibility layer).

The source tree you clone *is* the root file system of the running OS. Under QEMU, the guest mounts the repository directory, so an edit on the host is immediately visible in the guest.

Git holds the source and configuration, not the amd64 binaries. Those are imported from the 9legacy CD image (see section 2).

### Licensing
Original Plan 9 and 9legacy code is MIT licensed (`LICENSE_PLAN9FOUNDATION`). New PeteleOS code uses the Blue Oak Model License 1.0.0 (`LICENSE.md`), unless a file or directory says otherwise. Keep these files and `NOTICE`.

## 1.2 Design goals

These goals are what the current code and configuration show:

- **Simplicity.** One user, one machine, one role (terminal). Unneeded subsystems have been removed.
- **Everything is a file.** Devices, processes, the network and services appear as file trees.
- **Per-process name spaces.** Each process group can arrange its own view of the system.
- **One protocol.** Local and remote file services speak 9P.
- **Self-hosting.** The system compiles its own libraries, commands and kernels with its own compilers and `mk`.
- **Easy to hack on.** The host directory is the guest root, and scripts in `boot/` boot and test it.

### What a contributor should know first
C here is Plan 9 C, not POSIX C. The headers (`u.h`, `libc.h`), the system calls, the error model and the build tool are different. Read sections 3 to 6 before writing code.
