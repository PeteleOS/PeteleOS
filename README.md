PeteleOS is a simple, single-user personal operating system:
a trimmed Plan 9 terminal kernel (amd64, plus an arm64 build)
for the one user `glenda`. There is no CPU server, no auth
server, no window system (rio), and no APE. The README and
project-specific manpages describe the supported setup and boot path.

# License
License Information

This project contains code under different licenses.

1. Original Plan 9 and 9legacy code
   Copyright 2021 Plan 9 Foundation
   Licensed under the MIT License.
   See LICENSE_PLAN9FOUNDATION.

2. New code contributed by PeteleOS
   Licensed under the Blue Oak Model License 1.0.0.
   See LICENSE.md.

Unless otherwise stated in a source file or directory, new
original code in this project is licensed under the Blue Oak
Model License 1.0.0.


# How to use
## 1. Usage

`boot/qemu` runs Plan 9 under QEMU with this tree as the guest's root file
system. An edit on the host is an edit in the running system. By default it
serves the tree over a virtio-9p device and boots an ELF kernel with multiboot.

Quit QEMU with `Ctrl-a x`.

### 1.1. Prepare the tree

Do this once before the first boot.

1. Build the empty directories

Git won't store an empty directory. `boot/mkdirs` creates the ones Plan 9
expects, matching the original CD image.

```
./boot/mkdirs
```

2. Install the binaries

`boot/getbin` copies the amd64 binaries, libraries and kernels from the
9legacy CD image into the tree. Without arguments it downloads the image
from <http://9legacy.org/download/9legacy.iso.bz2>. It reads the image
with `9660srv` and `9p` from [plan9port](https://github.com/9fans/plan9port),
which must be installed. With `-linux` it mounts the image with
`sudo mount -t 9p` instead (root required), and an ISO path can be
passed as the first argument:

```
./boot/getbin
./boot/getbin -linux
./boot/getbin 9legacy.iso
```

### 1.2. virtio-9p mode

With no arguments `boot/qemu` boots the amd64 terminal kernel over virtio-9p, on
the serial console, with four CPUs and QEMU's slirp networking.

```
./boot/qemu                 ## amd64 terminal (default)
./boot/qemu -amd64         ## explicit (same as default)
./boot/qemu -smp 8         ## eight CPUs
./boot/qemu -vga           ## graphics window
```

PeteleOS is a single-user personal system: it boots as a terminal
only. There is no CPU server or auth server role, and the one user
is `glenda`. The local factotum still runs (with `-n`, no secstore)
as the user's own key store.

#### 1.2.1. Graphics

`-vga` opens a graphics window at 1920x1080 instead of the serial
console. Change the resolution with `vgasize` at the top of
`boot/qemu`. PeteleOS has no window system: the console `rc`
still runs there, just on the display instead of the serial line.

```
./boot/qemu -vga
```

## 2. Test

`boot/test` drives a guest through a CI task and reports on the serial console.

```
boot/test build           ## boot amd64, build the 64-bit architectures
boot/test smoke -amd64    ## boot amd64, compile and run the smoke test
```

The smoke test is `usr/glenda/src/smoke/smoke.c`. It checks the compiler and
library, then stresses the allocator, processes, pipes, the file system and the
network. The GitHub Actions workflow runs these checks when manually
dispatched (`workflow_dispatch`). See `.github/workflows/ci.yml`.

## 3. Thanks

We thank Russ Cox, who made the original scripts to easily boot a Plan 9 file
hierarchy on QEMU.