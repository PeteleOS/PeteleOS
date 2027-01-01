# 11. Security

Sources: `sys/src/9k/port/sysauth.c`, `dev.c`, `devcap.c`, `chan.c`, `sys/src/cmd/auth/factotum`, `sys/src/libauth`.

## 11.1 Threat model

PeteleOS is a **single-user** system. It does not try to protect users from each other. What matters:

| Boundary | Concern |
|---|---|
| network --> kernel and servers | malformed packets and protocol messages |
| file server --> client | a hostile 9P server returning bad data |
| data --> programs | archives, images, mail, documents |
| sandboxed process --> rest of system | name space and `RFNOMNT` |
| process --> secrets | keys held by factotum |
| guest --> host | the QEMU export of your checkout |

## 11.2 The permission model

### Identity
- `eve`, the host owner, is the constant `"glenda"`.
- `iseve()` always returns 1.
- Writing `/dev/user` fails with "permission denied"; `hostowner` accepts only `glenda`.

So every check of the form `if(!iseve())` currently passes. Keep such checks in new code as statements of intent, but **do not rely on them to restrict anything**.

### File permissions in the kernel
`devpermcheck` ignores the file's owner and applies the **owner** bits to every process. A mode of `0400` means nobody can write; the group and other bits have no effect for kernel devices.

Files on a file server (the host directory, fossil) are checked by that server. Under QEMU with `security_model=none`, the host process's permissions are the real limit.

### Capabilities (`#¤`)
`caphash` accepts the HMAC-SHA1 of a capability; `capuse` consumes `from@to@key` and changes the process's user. Hashes are single-use and at most 256 are kept. This is the Plan 9 mechanism used by login services; on a single-user system it has little use.

### What actually isolates processes
Name spaces and descriptors. A process can only use what it can name or already holds open.

## 11.3 factotum and secrets

`factotum` holds keys and speaks authentication protocols on behalf of programs, so that programs never see the secrets. It is started by `boot` with `-n` (no secstore), and serves `/mnt/factotum`.

| File | Use |
|---|---|
| `ctl` | add (`key ...`), delete (`delkey ...`), list keys |
| `rpc` | run a protocol conversation |
| `proto` | supported protocols |
| `confirm`, `needkey` | prompts to a user agent |
| `log` | events |

```rc
echo 'key proto=pass service=imap dom=example.com user=me !password=secret' >/mnt/factotum/ctl
cat /mnt/factotum/ctl      # attributes starting with ! are not shown
delkey 'service=imap'
```
Attributes that begin with `!` are secret. In C use `auth_getuserpasswd`, `auth_proxy`, `auth_rpc`; wipe any password copy before freeing it. Do not put secrets in arguments, environment variables or files in the checkout.

## 11.4 RFNOMNT and sandboxing

`rfork(RFNOMNT)` marks the name space group. Afterwards:
- attaching a device by `#` name is refused (`Enoattach`) except for `#|`, `#d`, `#e`, `#c` and `#p`;
- new mounts are refused.

A sandbox recipe:
```c
if(rfork(RFNAMEG|RFENVG|RFFDG) < 0)
	sysfatal("rfork: %r");
if(bind("/usr/glenda/tmp/box", "/tmp", MREPL|MCREATE) < 0)
	sysfatal("bind: %r");
/* hide what the child must not see */
if(bind("/usr/glenda/tmp/empty", "/usr/glenda/lib", MREPL) < 0)
	sysfatal("bind: %r");
/* close descriptors you do not want to pass on, then */
if(rfork(RFNOMNT|RFNOTEG) < 0)
	sysfatal("rfork: %r");
```
(Create the two directories first; the paths are only examples.)

Limits to remember:
- Everything still visible in the name space stays usable.
- Open descriptors survive; close them.
- `#c`, `#e` and `#p` remain attachable, and with one user `/proc` lets a process control others and read their memory. **`RFNOMNT` alone is not a strong sandbox.**
- `/srv` entries already bound can be opened; unmount or hide `/srv` before setting the flag.

## 11.5 Common C defects here

| Defect | Wrong | Right |
|---|---|---|
| unbounded copy | `strcpy(buf, s)`, `sprint(buf, ...)` | `strecpy(buf, buf+sizeof buf, s)`, `snprint` |
| format string | `print(s)` | `print("%s", s)` |
| integer overflow | `malloc(n * size)` | check `n <= Max/size` first |
| length check overflow | `if(off + n > len)` | `if(n > len - off)` with `off <= len` |
| missing NUL | treating `read` data as a string | read `sizeof buf - 1`, then `buf[n] = 0` |
| short read | assuming `read` fills the buffer | `readn` |
| parser runs past the end | `while(*p)` on packet data | `while(p < ep && *p)` |
| unchecked argument count | `cb->f[1]` | check `cb->nf` |
| path traversal | joining a client name to a root | `cleanname`, reject `..` |
| double free / use after free | free, then a handler frees again | set the pointer to nil |
| truncation | `int` from `vlong` length | keep the wider type, range check |


## 11.6 Review checklist
- [ ] Every length from outside is bounded before use, without overflow
- [ ] Every allocation is checked
- [ ] Parsers have an end pointer and check it before each access
- [ ] Secrets are wiped and never logged
- [ ] New servers check who may do what, and refuse by default
- [ ] Kernel error paths release exactly what they own
