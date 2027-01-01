# 12. Networking and Storage

Sources: `sys/src/9k/ip`, `sys/src/9k/port/netif.c`, `sys/src/9k/k10/devether.c`, `sys/src/cmd/ip`, `sys/src/cmd/ndb`, `sys/src/cmd/fossil`, `sys/src/cmd/venti`, `rc/bin/termrc`, `rc/bin/diskparts`.

## 12.1 The /net file system

The network is a file tree: `#I` (IP) and `#l` (Ethernet) bound on `/net`, plus the `cs` and `dns` servers.

```
/net/tcp/clone         open to get a new conversation
/net/tcp/3/ctl         commands
/net/tcp/3/data        the byte stream
/net/tcp/3/listen      open to accept a call
/net/tcp/3/local       local address
/net/tcp/3/remote      remote address
/net/tcp/3/status      state
/net/tcp/3/err
/net/udp/...           same layout
/net/ipifc/...         IP interfaces
/net/iproute           routing table
/net/arp
/net/ether0/...        Ethernet
/net/cs, /net/dns      name translation
```

### Making a connection by hand
1. Write `tcp!example.com!80` to `/net/cs`; read back the file to open and the string to write.
2. Open `/net/tcp/clone`; reading it gives the conversation number. The descriptor is the `ctl` file.
3. Write `connect 93.184.216.34!80` to it.
4. Open `data` and read and write.

To serve: write `announce *!8000` to `ctl`, then open `listen`; the open blocks until a call arrives and returns the new conversation's `ctl`. Accept by writing `accept` (implicit for TCP), then open its `data`.

`ctl` also accepts `bind`, `ttl`, `tos` and protocol specific messages.

`dial`, `announce` and `listen` do all this; use them. Because `/net` is a file tree, mounting another machine's `/net` gives you its network.

## 12.2 The IP stack

| File in `sys/src/9k/ip` | Role |
|---|---|
| `devip.c` | the `#I` file system, conversations |
| `ip.c`, `ipv6.c` | IP input and output, fragmentation |
| `icmp.c`, `icmp6.c` | ICMP |
| `tcp.c`, `udp.c`, `gre.c`, `ipmux.c` | protocols |
| `ipifc.c` | interfaces and media binding |
| `iproute.c`, `arp.c` | routing and address resolution |
| `ethermedium.c`, `loopbackmedium.c` | media |

Two extension interfaces (`ip/ip.h`):
- **`Proto`**: `connect, announce, bind, state, create, close, rcv, ctl, advise, stats, local, remote, inuse, gc`; registered with `Fsproto`.
- **`Medium`**: `name, hsize, mintu, maxtu, maclen, bind, unbind, bwrite, addmulti, remmulti, ares, areg, pref2addr, ...`.

Packets travel in `Block` lists: `rp` to `wp` is the valid data. Before reading a header, pull it into one block (`pullupblock`) and **check that it is long enough**.

### Configuration
```rc
ip/ipconfig                          # DHCP on ether0
ip/ipconfig ether /net/ether0 add 10.0.2.15 255.255.255.0
ip/ipconfig loopback /dev/null 127.1
cat /net/ipifc/0/status
cat /net/iproute
```
Interface `ctl` messages include `add`, `add6`, `try`, `remove`, `unbind`, `mtu`, `joinmulti`, `leavemulti`, `reassemble`, `iprouting`, `ra6`.

Under QEMU slirp the guest is typically `10.0.2.15`, the gateway `10.0.2.2` and DNS `10.0.2.3`.

### Naming
`ndb/cs` translates symbolic names to dial instructions; `ndb/dns` resolves domains. Data is in `/lib/ndb/local` and `common` (attribute=value tuples):
```
sys=myhost ether=525400123456 ip=10.0.2.15
	auth=...
```

### Services
`9aux/listen` runs a script per port from a service directory (`tcp564` style names). No services are started by default.

## 12.3 Ethernet drivers

`#l` (`k10/devether.c`) with the file interface from `port/netif.c`: `clone`, `addr`, `stats`, `ifstats` and numbered connections with `data`, `ctl`, `type`. Write `connect 2048` to `ctl` to receive IPv4 frames (`-1` for all).

`struct Ether` (`k10/etherif.h`): hardware info, `ctlr`, `ea`, MTUs and these methods:

| Method | Purpose |
|---|---|
| `attach` | start the controller (first use) |
| `transmit` | send what is queued on `oq` |
| `interrupt` | handler |
| `ifstat`, `ctl` | statistics and control |
| `detach`, `shutdown`, `power` | teardown |

### Writing a driver
```c
static int
xxxreset(Ether *edev)
{
	/* find the next unclaimed device; return -1 if none */
	/* fill edev->port, irq, tbdf, ea, mbps */
	edev->ctlr = ctlr;
	edev->attach = xxxattach;
	edev->transmit = xxxtransmit;
	edev->interrupt = xxxinterrupt;
	edev->ifstat = xxxifstat;
	edev->arg = edev;
	return 0;
}

void
etherxxxlink(void)
{
	addethercard("xxx", xxxreset);
}
```
- Receive: take a `Block`, set `wp` to the received length (after bounding it), call `etheriq(edev, bp, 1)`. With `fromwire` set, `etheriq` takes ownership and frees or queues it.
- Transmit: `bp = qget(edev->oq)`; free it after the hardware has finished.
- Add `etherxxx` under `link` in the configuration.

Copy the structure of `k10/ether8139.c`; the virtio driver is the one QEMU uses.

## 12.4 Disks and partitions

`#S` exposes storage as `/dev/sdXX/{ctl,data,raw,<partitions>}`. Drivers are listed under `sd` in the configuration (`sdvirtio`, `sdvirtio10`, `sdiahci`, `sdscsi` in `k10f`).

Partitions exist only in memory: `disk/fdisk -p` and `disk/prep -p` print commands which are written to `ctl`. `diskparts` does this at startup.

```rc
cat /dev/sd*/ctl
disk/fdisk -p /dev/sdC0/data
```
`fdisk -w`, `-a` and `prep -w`, `-a` modify the disk. `boot/qemu` attaches **no disk**; to experiment, add a scratch image to the QEMU command line in your own copy of the script.

## 12.5 fossil

fossil is a file server that keeps an active tree and snapshots on a disk partition, optionally archiving to venti.

```rc
fossil/flfmt /dev/sdC0/fossil                       # DESTROYS the partition
fossil/conf -w /dev/sdC0/fossil config.txt          # store the configuration
fossil/fossil -f /dev/sdC0/fossil                   # start
```
A configuration is a list of console commands:
```
fsys main config /dev/sdC0/fossil
fsys main open -V
fsys main
create /active/adm adm sys d775
users -w
srv -p fscons
srv fossil
```
`-V` runs without venti. The console is reached with `con -C /srv/fscons`. Useful commands: `fsys`, `users`, `uname`, `srv`, `listen`, `sync`, `snap`, `halt`, `check`, `printconfig`.

Tools: `fossil/flchk` (check), `fossil/dump`, `fossil/last`, `fossil/view`, `fossil/epoch`. `loadfossil partition root proto config` populates a new one. Read `sys/src/cmd/fossil/invariants` and `deadlock` before changing its locking.

## 12.6 venti

venti stores blocks addressed by the SHA-1 of their content: identical blocks are stored once and data is never overwritten.

| Component | Meaning |
|---|---|
| arenas | append-only data |
| index sections | score --> location |
| bloom filter | fast "not present" |
| configuration file | names the partitions |

Server tools are in `sys/src/cmd/venti/srv` (`fmtarenas`, `fmtisect`, `fmtbloom`, `fmtindex`, `venti`, `checkarenas`, `buildindex`); clients in `sys/src/cmd/venti` (`read`, `write`, `copy`, `sync`, `root`).

```rc
venti/fmtarenas arenas /dev/sdC0/arenas
venti/fmtisect isect /dev/sdC0/isect
venti/fmtindex venti.conf
venti/venti -c venti.conf
venti=tcp!127.1!17034 vac -f snap.vac /usr/glenda
```
`vac`, `unvac` and `vacfs` use venti for archives. Neither fossil nor venti is needed for the default QEMU setup.
