PeteleOS is a simple and stable operating system for personal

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

`boot/getbin` downloads the latest 9legacy CD image and copies the amd64
binaries, libraries and kernels into the tree. It reads the image with
`9660srv` and `9p` from [plan9port](https://github.com/9fans/plan9port), which
must be installed.

```
./boot/getbin
```

### 1.2. virtio-9p mode

With no arguments `boot/qemu` boots the amd64 terminal kernel over virtio-9p, on
the serial console, with four CPUs and QEMU's slirp networking.

```
./boot/qemu                 ## amd64 terminal (default)
./boot/qemu -smp 8          ## eight CPUs
```

PeteleOS is a single-user personal system: it boots as a terminal
only. There is no CPU server or auth server role, and the one user
is `glenda`. The local factotum still runs (with `-n`, no secstore)
as the user's own key store.

#### 1.2.1. Graphics

`-vga` opens a window and runs rio at 1920x1080. Change the resolution with
`vgasize` at the top of `boot/qemu`.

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
network. GitHub Actions runs both on every push and pull request. See
`.github/workflows/ci.yml`.

## 3. Thanks

We thank Russ Cox, who made the original scripts to easily boot a Plan 9 file
hierarchy on QEMU.