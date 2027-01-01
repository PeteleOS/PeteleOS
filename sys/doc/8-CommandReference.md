# 8. Command Reference

Sources: `sys/src/cmd`, `rc/bin`. Synopses follow the usage messages in the source where a command has one; the others are written from the command's conventional Plan 9 interface, so check the source before depending on a rare option.

## 8.0 Conventions

- Options are single letters. Grouping (`-lr`) works for most programs.
- Most filters read standard input when no file is given.
- Exit status is a string; empty means success.
- "Source" is relative to `sys/src/cmd`.

## 8.1 Shell and scripting

The shell is `rc`. `echo`, `test`, `read` and friends are ordinary programs.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `rc` | `rc [-srdiIlxepvV] [-c arg] [-m command] [file [arg ...]]` | The shell. `-c` run a string, `-e` exit on error, `-x` trace, `-l` login (read profile), `-i` interactive. | `rc -x script.rc` | `rc/` |
| `echo` | `echo [-n] [arg ...]` | Print arguments; `-n` omits the newline. | `echo -n ready` | `echo.c` |
| `test` | `test expr` | Evaluate a condition: `-e -f -d -r -w -x` file tests, `-s` non-empty, `=`, `!=`, `-eq -lt -gt`, `!`, `-a`, `-o`. | `test -e /srv/cs && echo cs up` | `test.c` |
| `read` | `read [-m] [-n nlines] [files...]` | Copy one line (or `-n` lines, `-m` all, line by line) from input. | `` name=`{read} `` | `read.c` |
| `seq` | `seq [-fformat] [-w] [first [incr]] last` | Print numbers; `-w` pads with zeros. | `` for(i in `{seq 1 5}) echo $i `` | `seq.c` |
| `basename` | `basename [-d] string [suffix]` | Last path element; `-d` gives the directory. | `basename /a/b.c .c` | `basename.c` |
| `cleanname` | `cleanname [-d pwd] name...` | Canonicalise path names. | `cleanname a//b/../c` | `cleanname.c` |
| `pwd` | `pwd` | Print the working directory. | `pwd` | `pwd.c` |
| `sleep` | `sleep seconds` | Pause. | `sleep 2` | `sleep.c` |
| `time` | `time command` | Report user, system and real time. | `time mk` | `time.c` |
| `factor` | `factor [number]` | Prime factors. | `factor 360` | `factor.c` |
| `primes` | `primes [start [finish]]` | List primes. | `primes 1 100` | `primes.c` |
| `random` | `random [-s nch]` | Random number or `-s` random string. | `random -s 16` | `random.c` |
| `pipefile` | `pipefile [-d] [-r command] [-w command] file` | Put filters in front of reads and writes of a file. | `pipefile -r 'tr a-z A-Z' /tmp/f` | `pipefile.c` |
| `syscall` | `syscall [-ox] entry [args]` | Invoke a system call from the shell; `buf` passes a 1 MB buffer. | `syscall -o write 1 hello 5` | `syscall/` |

## 8.2 Files and directories

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `ls` | `ls [-dlmnpqrstuFQT] [file ...]` | List. `-l` long, `-d` the directory itself, `-q` qid, `-t` by time, `-r` reverse. | `ls -l /srv` | `ls.c` |
| `cat` | `cat [file ...]` | Concatenate to standard output. | `cat /dev/user` | `cat.c` |
| `cp` | `cp [-gux] fromfile tofile` | Copy; `-g` keep group, `-u` keep owner, `-x` keep mode and mtime. | `cp -x a b` | `cp.c` |
| `fcp` | `fcp [-gux] fromfile tofile` | Copy with parallel requests, faster over high-latency 9P. | `fcp big /n/host/big` | `fcp.c` |
| `mv` | `mv fromfile tofile` | Rename or move. | `mv a b` | `mv.c` |
| `rm` | `rm [-fr] file ...` | Remove; `-r` recursive, `-f` ignore errors. | `rm -rf /tmp/build` | `rm.c` |
| `mkdir` | `mkdir [-p] [-m mode] dir...` | Create directories. | `mkdir -p a/b/c` | `mkdir.c` |
| `chmod` | `chmod mode file ...` | Octal or symbolic (`[who]op[rwxalt]`). | `chmod +x script` | `chmod.c` |
| `chgrp` | `chgrp [-uo] group file ...` | Change group (`-u`, `-o` change owner). | `chgrp sys file` | `chgrp.c` |
| `touch` | `touch [-c] [-t time] files` | Update mtime; `-c` do not create. | `touch mkfile` | `touch.c` |
| `mtime` | `mtime file...` | Print modification times. | `mtime /amd64/bin/ls` | `mtime.c` |
| `du` | `du [-aefhnqstu] [-b size] [-p si-pfx] [file ...]` | Disk usage; `-a` all files, `-s` summary, `-h` readable. | `du -sh /sys/src` | `du.c` |
| `walk` | `walk [-udftx] [-n mind,maxd] [-e statfmt] [file ...]` | List a tree recursively; `-d` directories, `-f` files. | `walk -f /rc` | `walk.c` |
| `file` | `file [-m] [file...]` | Guess the type; `-m` MIME. | `file /bin/ls` | `file.c` |
| `lnfs` | `lnfs [-r] [-s srvname] mountpoint` | Allow long names on servers that limit them. | `lnfs /n/old` | `lnfs.c` |
| `unlnfs` | `unlnfs` | Companion of `lnfs` that restores names. | `unlnfs` | `unlnfs.c` |
| `dd` | `dd [-if file] [-of file] [-bs n] [-count n] [-skip n] [-seek n]` | Block copy and conversion. | `dd -if /dev/zero -of z -bs 1k -count 4` | `dd.c` |
| `split` | `split [-n num] [-e exp] [-f stem] [-s suff] [-x] [-i] [file]` | Split by lines or pattern. | `split -n 100 big` | `split.c` |
| `bsplit` | `bsplit [-d] [-p pfx] [-s size] [file...]` | Split by bytes. | `bsplit -s 1000000 img` | `bsplit.c` |
| `tee` | `tee [-ai] [file ...]` | Copy input to output and files; `-a` append. | `mk \|[2=1] tee log` | `tee.c` |
| `history` | `history [-bDfuv] [-d dumpfs] [-s yyyymmdd] files` | Versions of a file in a dump file system. | `history lib/profile` | `history.c` |

## 8.3 Text processing

Regular expressions are described by the `libregexp` library.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `grep` | `grep [-options] [-e pattern] [-f patternfile] [file ...]` | `-i` ignore case, `-n` line numbers, `-v` invert, `-s` silent, `-c` count, `-l` names. | `grep -n waserror devsrv.c` | `grep/` |
| `sed` | `sed [-n] [-g] [-e script] [-f sfile] [file ...]` | Stream editor. | `sed 's/foo/bar/g' f` | `sed.c` |
| `ed` | `ed [-o] [file]` | Line editor; `w` writes, `q` quits, `,p` prints all. | `ed lib/profile` | `ed.c` |
| `awk` | `awk [-F fs] [-v var=value] [-f progfile \| 'prog'] [file ...]` | Pattern scanning. Not built here (APE); imported binary. | `ps \| awk '{print $1}'` | `awk/` |
| `sort` | `sort [-cmubdfiMnr] [-tx] [+pos] [-o out] [file ...]` | `-n` numeric, `-r` reverse, `-u` unique. | `du \| sort -nr` | `sort.c` |
| `uniq` | `uniq [-udc] [+-num] [file]` | Collapse repeated adjacent lines; `-c` count. | `sort w \| uniq -c` | `uniq.c` |
| `tr` | `tr [-cds] [string1 [string2]]` | Translate; `-d` delete, `-s` squeeze, `-c` complement. | `tr a-z A-Z` | `tr.c` |
| `wc` | `wc [-lwrbc] [file ...]` | Count lines, words, runes, bad runes, bytes. | `wc -l *.c` | `wc.c` |
| `tail` | `tail [-n N] [-c N] [-f] [-r] [file]` | Last part; `-f` follow, `-r` reverse. | `tail -f /sys/log/dns` | `tail.c` |
| `pr` | `pr [options] [file ...]` | Paginate. | `pr file.c` | `pr.c` |
| `p` | `p [-number] [file ...]` | Page a screenful at a time. | `p README.md` | `p.c` |
| `mc` | `mc [-nwidth] [file ...]` | Arrange in columns. | `ls \| mc` | `mc.c` |
| `col` | `col [-bfx]` | Filter reverse line motions. | `man ls \| col -b` | `col.c` |
| `fmt` | `fmt [-j] [-i indent] [-l length] [file...]` | Re-flow text; `-j` join lines. | `fmt -l 72 msg` | `fmt.c` |
| `join` | `join [-1 x -2 y] [-o list] file1 file2` | Relational join of sorted files. | `join a b` | `join.c` |
| `comm` | `comm [-123] file1 file2` | Compare sorted files. | `comm -12 a b` | `comm.c` |
| `cmp` | `cmp [-lLs] file1 file2 [offset1 [offset2]]` | Byte comparison; `-s` status only. | `cmp -s a b` | `cmp.c` |
| `diff` | `diff [-abcefmnrw] file1 file2` | Line differences; `-r` recursive, `-c`/`-u` context style. | `diff -r a b` | `diff/` |
| `idiff` | `idiff [-bw] file1 file2` | Interactive merge. | `idiff old new` | `idiff.c` |
| `freq` | `freq [-cdorx] [file ...]` | Character frequencies. | `freq -c f` | `freq.c` |
| `strings` | `strings [-m min] [file...]` | Printable strings in a binary. | `strings 6.out` | `strings.c` |
| `xd` | `xd [-u] [-r] [-s] [-a{odx}] [-c\|{b1w2l4v8}{odx}] file ...` | Hex dump. | `xd -b f` | `xd.c` |
| `iconv` | `iconv [-u] [-c chanstr] [file]` | Image channel conversion. | `iconv -c r8g8b8 img` | `iconv.c` |
| `unicode` | `unicode [-nt] hexmin-hexmax \| characters` | Map runes and code points. | `unicode 0061-0063` | `unicode.c` |
| `ascii` | `ascii [-8cnt] [-dox \| -b n] [text]` | ASCII codes. | `ascii -x A` | `ascii.c` |
| `deroff` | `deroff [-nw_pi] [-m m\|s\|l] [file ...]` | Strip troff commands. | `deroff doc.ms` | `deroff.c` |
| `html2ms` | `html2ms [file]` | Convert HTML to troff ms. | `html2ms page.html` | `html2ms.c` |
| `ms2html` | `ms2html [-q] [-b basename] [-d xx] [-t title]` | Convert ms to HTML. | `ms2html <doc.ms` | `ms2html.c` |

## 8.4 Calculators, dates and references

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `bc` | `bc [-cdls] [file ...]` | Arbitrary precision calculator language; `-l` math library. | `echo '2^64' \| bc` | `bc_parse.c` |
| `dc` | `dc [file]` | Reverse Polish desk calculator. | `echo '2 3 + p' \| dc` | `dc.c` |
| `hoc` | `hoc [-e expr] [file ...]` | Floating point calculator language. | `hoc -e '1/3'` | `hoc/` |
| `units` | `units [-v] [file]` | Unit conversion. | `units` | `units_parse.c` |
| `date` | `date [-un] [seconds]` | `-u` UTC, `-n` seconds since epoch. | `date -n` | `date.c` |
| `seconds` | `seconds date-time ...` | Parse a date into epoch seconds. | `seconds '1 Jan 2027'` | `seconds.c` |
| `cal` | `cal [month] [year]` | Calendar. | `cal 1 2027` | `cal.c` |
| `calendar` | `calendar [-dy] [-p days] [files ...]` | Print upcoming dated entries. | `calendar -p 7` | `calendar.c` |
| `news` | `news [-a] [-n] [item ...]` | Read `/lib/news`. | `news` | `news.c` |

## 8.5 Processes and system

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `ps` | `ps [-apr]` | Processes; `-a` arguments, `-r` real time, `-p` priorities. | `ps -a` | `ps.c` |
| `ns` | `ns [-r] [pid]` | Print the commands that reproduce a name space. | `ns 1` | `ns.c` |
| `bind` | `bind [-q] [-b\|-a\|-c\|-bc\|-ac] new old` | Alias in the name space. | `bind -a /n/x/bin /bin` | `bind.c` |
| `mount` | `mount [-a\|-b] [-cnqC] [-k keypattern] /srv/service dir [spec]` | Attach a 9P service; `-n` no authentication. | `mount -c /srv/ramfs /n/r` | `mount.c` |
| `unmount` | `unmount [new] old` | Undo bind or mount. | `unmount /n/r` | `unmount.c` |
| `swap` | `swap path` | Add a swap file or partition. | `swap /dev/sdC0/swap` | `swap.c` |
| `stats` | `stats [-O] [-S scale] [-LY] [-flags] [machine...]` | Graphical load monitor (needs graphics). | `stats -lem` | `stats.c` |
| `kprof` | `kprof text data` | Summarise kernel profile. | `kprof /amd64/9k10f /dev/kpdata` | `kprof.c` |
| `prof` | `prof [-dr] [a.out] [prof.out]` | User profile report (link with `6l -p`). | `prof 6.out` | `prof.c` |
| `tprof` | `tprof pid [binary]` | Sampled profile of a running process. | `tprof 123` | `tprof.c` |
| `ktrace` | `ktrace [-i] kernel pc sp [link]` | Stack trace from kernel addresses. | `ktrace /amd64/9k10f pc sp` | `ktrace.c` |
| `ratrace` | `ratrace [-c cmd [arg...]] \| [pid]` | System call trace. | `ratrace -c ls /tmp` | `ratrace.c` |
| `trace` | `trace [-d profdev] [-w] [-v] [-t triggerproc] [processes]` | Graphical scheduler trace. | `trace 123` | `trace.c` |
| `init` | `init [-t\|-c] [-m] [cmd]` | First user process; started by boot only. | `(not run by hand)` | `init.c` |
| `mntgen` | `mntgen [-s srvname] [mtpt]` | Create mount points on demand. | `mntgen -s slashn` | `mntgen.c` |
| `lock` | `lock [-dw] lock [command [file]...]` | Run a command holding an exclusive-use lock file. | `lock /tmp/l mk` | `lock.c` |
| `screenlock` | `screenlock` | Lock the screen (graphics). | `screenlock` | `screenlock.c` |
| `winwatch` | `winwatch [-e exclude] [-f font]` | Window list; needs rio, which is not included. | `winwatch` | `winwatch.c` |

## 8.6 Development tools

Compilers, linkers and `mk` are covered in section 6.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `6c` | `6c [-FVwSNa] [-D d] [-I dir] [-o obj] file.c` | amd64 C compiler. | `6c -FVw a.c` | `6c/` |
| `7c` | `7c [options] file.c` | arm64 C compiler. | `7c -FVw a.c` | `7c/` |
| `6a` | `6a [-o obj] [-D d] [-I dir] file.s` | amd64 assembler. | `6a l.s` | `6a/` |
| `7a` | `7a [options] file.s` | arm64 assembler. | `7a l.s` | `7a/` |
| `ja` | `ja [options] file.s` | riscv64 assembler sources are present. | `ja l.s` | `ja/` |
| `jc` | `jc [options] file.c` | riscv64 compiler sources. | `jc a.c` | `jc/` |
| `jl` | `jl [options] objects` | riscv64 linker sources. | `jl a.j` | `jl/` |
| `6l` | `6l [-o out] [-L dir] [-T addr] [-E entry] [-H n] [-p] objects` | amd64 linker. | `6l -o a a.6` | `6l/` |
| `7l` | `7l [options] objects` | arm64 linker. | `7l -o a a.7` | `7l/` |
| `cc` | `(shared front end, not a command)` | Common compiler code used by 6c, 7c, jc. | `-` | `cc/` |
| `ld` | `(shared linker code, not a command)` | Common linker support. | `-` | `ld/` |
| `cpp` | `cpp [-options] [in [out]]` | ANSI C preprocessor. | `cpp a.c` | `cpp/` |
| `cb` | `cb [-sj] [-l width]` | C pretty-printer. | `cb a.c` | `cb/` |
| `calls` | `calls [-ptv] [-f func] [-w width] [-D d] [-U u] [-I dir] [file...]` | Static call graph. | `calls -f main *.c` | `calls.c` |
| `mk` | `mk [-f file] [-n] [-a] [-e] [-t] [-k] [-i] [-d[egp]] [targets ...]` | Build tool. | `mk install` | `mk/` |
| `ar` | `ar key [posname] archive files ...` | Archives: `v` verbose, `u` update, `r` replace, `t` list, `x` extract. | `ar vu libx.a a.6` | `ar.c` |
| `nm` | `nm [-aghnsTu] file ...` | Symbol table. | `nm -n 6.out` | `nm.c` |
| `size` | `size [a.out ...]` | Segment sizes. | `size /bin/ls` | `size.c` |
| `strip` | `strip [-o ofile] file ...` | Remove symbols. | `strip -o small 6.out` | `strip.c` |
| `yacc` | `yacc [-Dn] [-vdS] [-o out] [-s stem] grammar` | Parser generator. | `yacc -d g.y` | `yacc.c` |
| `lex` | `lex [-tvn] [file]` | Lexer generator. | `lex l.l` | `lex/` |
| `mpc` | `mpc [file]` | Compile big-integer expressions to libmp calls. | `mpc f.mp` | `mpc_parse.c` |
| `git` | `git/<command>` | Git client in C and rc: `clone`, `pull`, `push`, `commit`, `add`, `rm`, `diff`, `log`, `branch`, `merge`, `rebase`, `revert`. `git/fs` serves a repository as files. | `git/clone https://host/repo` | `git/` |

## 8.7 Archives and compression

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `tar` | `tar {crtx}[PRTfgikmpsuvz] [archive] [files...]` | `c` create, `x` extract, `t` list, `f` archive name, `z` gzip. | `tar czf a.tgz dir` | `tar.c` |
| `tarsplit` | `tarsplit [-p pfx] [-s size] [file]...` | Split into tar pieces (`tarcat` joins). | `tarsplit -s 100m big` | `tarsplit/` |
| `gzip` | `gzip [-vcD] [-1-9] [file ...]` | Compress; `gunzip` expands, `zip`/`unzip` handle zip files. | `gzip -9 log` | `gzip/` |
| `bzip2` | `bzip2 [-vcD] [-1-9] [file ...]` | `bunzip2` expands, `bzip2recover` salvages. | `bunzip2 f.bz2` | `bzip2/` |
| `compress` | `compress [-cdfDV] [-b maxbits] [file ...]` | LZW compression. | `compress f` | `compress/` |
| `tapefs` | `tapefs/tarfs [-s] [-m mountpoint] file` | Mount tar, cpio, zip and old Unix dumps. | `tarfs a.tar` | `tapefs/` |
| `archfs` | `archfs [-abcC] [-m mtpt] archfile` | Mount an mkfs archive. | `archfs dist.arch` | `archfs.c` |
| `paqfs` | `paqfs [-disv] [-c cachesize] [-m mtpt] [-M msize] paqfile` | Mount a compressed paq image; `mkpaqfs -o out root` creates one. | `mkpaqfs -o r.paq root` | `paqfs/` |
| `vac` | `vac [-h host] [-f out.vac] files` | Archive into venti; `unvac` extracts, `vacfs` mounts. | `vac -f s.vac /sys/src` | `vac/` |
| `sum` | `sum [-r5] [files]` | Checksums. | `sum f` | `sum.c` |
| `md5sum` | `md5sum [file...]` | MD5 digest. | `md5sum f` | `md5sum.c` |
| `sha1sum` | `sha1sum [-2 bits] [file...]` | SHA-1, or SHA-2 with `-2`. | `sha1sum -2 256 f` | `sha1sum.c` |

## 8.8 File servers and foreign file systems

Each serves a tree over 9P; see section 3.4.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `ramfs` | `ramfs [-Dipsu] [-m mountpoint] [-S srvname]` | Memory files; `-p` private memory, `-u` no limit. | `ramfs -m /tmp` | `ramfs.c` |
| `srvfs` | `srvfs [-dR] [-p perm] [-P patternfile] [-e exportfs] srvname path` | Publish a directory in /srv (runs /bin/exportfs). | `srvfs x /usr/glenda` | `srvfs.c` |
| `iostats` | `iostats [-d] [-f debugfile] cmds [args ...]` | Measure 9P traffic of a command. | `iostats mk` | `iostats/` |
| `dossrv` | `dossrv [-v] [-s] [-f devicefile] [srvname]` | FAT file systems. | `dossrv; mount /srv/dos /n/a /dev/sdC0/dos` | `dossrv/` |
| `9660srv` | `9660srv [-v] [-9Jr] [-s] [-f devicefile] [srvname]` | ISO 9660. | `9660srv -f x.iso` | `9660srv/` |
| `ext2srv` | `ext2srv [-v] [-s] [-r] [-p passwd] [-g group] [-f devicefile] [srvname]` | ext2; `-r` read-only. | `ext2srv -r -f /dev/sdC0/linux` | `ext2srv/` |
| `fossil` | `fossil [-Dt] [-c cmd] [-f partition] [-m %]` | Disk file server (section 12). | `fossil -f /dev/sdC0/fossil` | `fossil/` |
| `venti` | `venti/<command>` | Content-addressed block store and its tools. | `venti/read -h host score` | `venti/` |
| `cifs` | `cifs [-d name] [-Dvb] [-a method] [-s srv] [-n called] [-m mtpt] host [share...]` | SMB client. | `cifs server share` | `cifs/` |
| `nfs` | `nfs [-DRv] [-p perm] [-s srvname] [-u passwd group] addr` | NFS client. | `nfs host!2049` | `nfs.c` |
| `9nfs` | `9nfs/<server> [-ns] [-a dialstring] ...` | Export 9P trees to NFS clients. | `9nfs/nfsserver` | `9nfs/` |
| `execnet` | `execnet [-n exec] [/net]` | Run commands as network connections. | `execnet` | `execnet/` |
| `cdfs` | `cdfs [-Dv] [-d /dev/sdD0] [-m mtpt]` | CD and DVD tracks as files. | `cdfs -d /dev/sdD0` | `cdfs/` |
| `rdbfs` | `rdbfs [-p procnum] [-s srvname] [-t textfile] [serialport]` | Remote kernel debugging over serial. | `rdbfs -t kernel /dev/eia0` | `rdbfs.c` |
| `snap` | `snap [-o snapfile] pid...` | Snapshot processes; `snapfs file` serves them for debugging. | `snap -o s 123` | `snap/` |
| `unix` | `u9fs [-Dnz] [-a authmethod] [-m msize] [-u user] [root]` | Host-side tools: `u9fs` serves a Unix tree; `winplumb`, `netkey`. | `(runs on Unix)` | `unix/` |

## 8.9 Disks and devices

These can destroy data. Check the device name first.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `disk` | `disk/<tool>` | `fdisk`, `prep` partitioning; `format` FAT; `mbr`; `mkfs`, `mkext`; `partfs` partitions of an image; `mk9660`, `dump9660`. | `disk/fdisk -aw /dev/sdC0/data` | `disk/` |
| `scuzz` | `scuzz [-6eq] [-m maxio] [[-r] /dev/sdXX]` | Interactive SCSI tool. | `scuzz /dev/sdD0` | `scuzz/` |
| `ecp` | `ecp [-bcprvZ] [-B blocksz] [-e errs] [-s sectsz] [-i issect] [-o ossect] sectors from to` | Careful sector copy with error handling. | `ecp 0 /dev/sdC0/data copy` | `ecp.c` |
| `usb` | `usb/<driver> [-d] [-N nb]` | `usbd`, `kb`, `disk`, `ether`, `serial`, `print`, `audio`. | `usb/usbd` | `usb/` |
| `kbmap` | `kbmap [file...]` | Choose a keyboard map (graphics). | `kbmap` | `kbmap.c` |
| `getmap` | `getmap colormap` | Load a colour map. | `getmap gamma` | `getmap.c` |
| `cec` | `cec [-dp] [-c esc] [-e ea] [-h host] [-s shelf] [-S srv] interface` | Ethernet console to Coraid shelves. | `cec /net/ether0` | `cec/` |
| `telco` | `telco [-vp] [-i srcid] dev ...` | Modem server. | `telco /dev/eia1` | `telco/` |

## 8.10 Networking

See section 12 for how these fit together.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `ip` | `ip/<tool>` | `ipconfig`, `ping [-6alq] [-n count] dest`, `traceroute`, `dhcpd`, `httpd`, `ftpfs`, `ppp`, `pppoe`, `6in4`, `linklocal`, `snoopy`, `wol`. | `ip/ping -n 3 10.0.2.2` | `ip/` |
| `ndb` | `ndb/<tool>` | `cs`, `dns`, `csquery`, `dnsquery`, `query attr value [rattr]`, `ipquery`, `mkhash`. | `ndb/query sys localhost` | `ndb/` |
| `netstat` | `netstat [-in] [-p proto] [network-dir]` | Show connections; `-i` interfaces. | `netstat -n` | `netstat.c` |
| `9con` | `con [-CdnrRsTv] [-b baud] [-l [user]] [-c cmd] [-S svc] net!host[!service]` | Terminal connection; also `xms`, `xmr`, `hayes`. | `9con/con -C tcp!host!23` | `9con/` |
| `hget` | `hget [-dhv] [-o outfile] [-p body] [-x netmtpt] [-r header] url` | Fetch HTTP(S). | `hget -o f http://example.com/` | `hget.c` |
| `webfsget` | `webfsget [-b baseurl] [-m mtpt] [-p postbody] url` | Fetch through webfs. | `webfsget http://example.com` | `webfsget.c` |
| `webcookies` | `webcookies [-f file] [-m mtpt] [-s service]` | Cookie file server. | `webcookies` | `webcookies.c` |
| `tlsclient` | `tlsclient [-t thumbfile] [-x exclude] [-n servername] dialstring` | TLS wrapper on stdin/stdout. | `tlsclient -n example.com tcp!example.com!443` | `tlsclient.c` |
| `tlssrv` | `tlssrv -c cert [-D] [-T timeout] [-l log] [-r remotesys] [cmd args...]` | Server side of TLS. | `tlssrv -c c.pem /bin/cat` | `tlssrv.c` |
| `aan` | `aan [-cd] [-m maxto] dialstring\|netdir` | Keep a connection alive across network drops. | `aan -c tcp!host!1234` | `aan.c` |
| `ssh2` | `ssh2/ssh2 [-dkKmr] [-l user] [-n dir] [-z attr=val] addr [cmd]` | SSH 2 client; `netssh` provides /net/ssh, `rsa2ssh2` converts keys. | `ssh2/ssh2 user@host` | `ssh2/` |
| `dial` | `dial/expect [-q] [-t secs] good [bad ...]` | Script serial or network dialogs: `expect`, `pass`, `drain`, `at`. | `dial/expect -t 30 login:` | `dial/` |
| `ratfs` | `ratfs` | Mail blocklist file server. | `ratfs` | `ratfs/` |

## 8.11 Authentication

See section 11.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `auth` | `auth/factotum [-DSdknpu] [-a authaddr] [-m mtpt] [-s service]` | Key agent; `-n` no secstore. `auth/rsa2any` converts RSA keys. | `auth/factotum -n` | `auth/` |

## 8.12 Auxiliary programs (9aux)

Run as `9aux/name`. Mostly started by scripts.

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `9aux` | `9aux/<name>` | `listen [-q] [-d servdir] [-t trustdir] [proto]` network service listener; `listen1 [-tv] addr cmd` one service; `timesync` clock; `mouse port`, `vga` display, `realemu`; `apm`, `accupoint`; `consolefs`, `clog`; `trampoline` port forwarder; `stub`, `depend`; `searchfs`; `wpa` Wi-Fi keys; `statusbar`; `acidleak` leak finder; `data2s`; `mklatinkbd`; `nfsmount`, `portmap`; `disksim`; `flashfs`, `gps`, `na`. | `9aux/listen1 'tcp!*!7777' /bin/date` | `9aux/` |

## 8.13 Images, typesetting and toys

| Command | Synopsis | Purpose and main options | Example | Source |
|---|---|---|---|---|
| `crop` | `crop [-b rgb] [-c rgb] [-i inset\|-r R\|-x dx\|-y dy] [-t tx ty] [image]` | Crop Plan 9 images. | `crop -i 10 img` | `crop.c` |
| `resample` | `resample [-x xsize] [-y ysize] [image]` | Scale an image. | `resample -x 50% img` | `resample.c` |
| `colors` | `colors [-rx]` | Show the colour map. | `colors` | `colors.c` |
| `gview` | `gview [options] [file]` | Interactive graph viewer. | `gview points` | `gview.c` |
| `histogram` | `histogram [-h] [-c i] [-r rect] [-s scale] [-t title] [-v max]` | Live histogram of numbers on stdin. | `... \| histogram` | `histogram.c` |
| `lens` | `lens` | Screen magnifier. | `lens` | `lens.c` |
| `clock` | `clock` | Graphical clock. | `clock` | `clock.c` |
| `mug` | `mug [file.bit]` | Face editor. | `mug` | `mug.c` |
| `tweak` | `tweak [file]` | Bitmap and font editor. | `tweak icon` | `tweak.c` |
| `eqn` | `eqn [file ...]` | Equation preprocessor; imported binary. | `eqn doc` | `eqn/` |
| `tbl` | `tbl [file ...]` | Table preprocessor. | `tbl doc` | `tbl/` |
| `troff` | `troff [options] [file ...]` | Typesetter; imported binary (APE). | `nroff -man page` | `troff/` |
| `pbd` | `pbd` | Print the base name of the working directory. | `pbd` | `pbd.c` |
| `pump` | `pump [-b iando] [-d s] [-f out] [-i n] [-k kb] [-o n] [files]` | Buffered streaming copy. | `pump -k 4096 f >/dev/audio` | `pump.c` |

## 8.14 Scripts in `rc/bin`

These are readable `rc` scripts; the file is the documentation.

### Startup and shutdown

| Script | Usage | Purpose |
|---|---|---|
| `termrc` | `. /rc/bin/termrc` | Terminal startup (section 2.2). |
| `termrc.local` | `(sourced by termrc)` | Site additions. |
| `usbstart` | `usbstart` | Start the USB daemon. |
| `reboot` | `reboot [kernel]` | Write to `/dev/reboot`. |
| `fshalt` | `fshalt [-r] [new-kernel]` | Sync file servers, halt or reboot. |
| `setrtc` | `setrtc` | Copy system time to the hardware clock. |

### Process control (these print commands; pipe to rc)

| Script | Usage | Purpose |
|---|---|---|
| `kill` | `kill name \| rc` | Send kill notes. |
| `slay` | `slay name \| rc` | Kill through `ctl`. |
| `fkill` | `fkill name` | Force kill: prints `chmod 666 ctl; echo kill > ctl` for matching processes. |
| `broke` | `broke [user] \| rc` | Remove broken processes. |
| `stop` | `stop name \| rc` | Stop. |
| `start` | `start name \| rc` | Resume. |
| `dontkill` | `dontkill regexp` | Protect matching processes from the out-of-memory killer. |
| `psu` | `psu [user]` | ps for one user. |
| `who` | `who` | Users with processes. |

### Files, mounting and disks

| Script | Usage | Purpose |
|---|---|---|
| `9fs` | `9fs service [mountpoint]` | Dial and mount well-known servers. |
| `dircp` | `dircp src dest` | Copy a tree with tar. |
| `lc` | `lc [dir]` | `ls -p` in columns. |
| `diskparts` | `diskparts [/dev/sd??]` | Read partition tables. |
| `dosmnt` | `dosmnt N mntpt` | Mount DOS partition N. |
| `eject` | `eject [unit]` | Eject media. |
| `dmaon` | `dmaon [ctl ...]` | Enable IDE DMA. |
| `addaoe` | `addaoe let unit` | Add an AoE unit. |
| `9fat_` | `9fat: [disk]` | Mount the 9fat boot partition. |
| `a_` | `a: [mountpoint]` | Mount floppy A. |
| `b_` | `b: [mountpoint]` | Mount floppy B. |
| `c_` | `c: [disk]` | Mount the DOS C partition. |
| `usbfat_` | `usbfat: [disk [mtpt]]` | Mount USB FAT. |
| `usbeject` | `usbeject disks` | Unmount USB disks. |
| `loadfossil` | `loadfossil partition root proto fossil.conf` | Populate a fossil partition. |
| `bundle` | `bundle files` | Self-extracting rc archive. |
| `uncompress` | `uncompress file` | `compress -d`. |

### Network

| Script | Usage | Purpose |
|---|---|---|
| `ipconf/` | `ipconf/{inside,outside,lra,theworld}` | Site IP configuration fragments. |
| `ipv6on` | `ipv6on [netdir ndbfile]` | Enable IPv6. |
| `ssh` | `ssh host cmd` | Wrapper for ssh2. |
| `srvssh` | `srvssh host` | u9fs over SSH. |
| `tlsclienttunnel` | `tlsclienttunnel cryptaddr plainaddr cert.thumb` | Client TLS tunnel. |
| `tlssrvtunnel` | `tlssrvtunnel plainaddr cryptaddr cert.pem` | Server TLS tunnel. |
| `tel` | `tel name` | Look up a phone list. |
| `whois` | `whois name` | Whois query. |
| `vwhois` | `vwhois domain` | Verisign-style whois. |
| `weather` | `weather [city]` | Weather report. |
| `wloc` | `wloc` | Wi-Fi location helper. |

### Documentation, keys and miscellany

| Script | Usage | Purpose |
|---|---|---|
| `man` | `man [-t] [section] title` | Format manual pages (empty once you remove sys/man). |
| `lookman` | `lookman key ...` | Search manual index. |
| `sig` | `sig key ...` | Function signatures from section 2 of the manual. |
| `C` | `C system` | Connect to a system console. |
| `E` | `E file` | Edit in B and wait. |
| `await` | `await secs cmd ...` | Wait at most secs for a command. |
| `delkey` | `delkey pattern` | Delete factotum keys. |
| `label` | `label word ...` | Set the window label. |
| `go.fishing` | `go.fishing` | Vacation mail responder. |
| `membername` | `membername` | List member names from a here-document. |
| `patch/` | `patch/{create,diff,list,apply,undo,...}` | Bell Labs patch workflow. |
| `pc/` | `pc/...` | PC setup helpers. |
| `uptime` | `uptime` | Time since boot. |
| `mousereset` | `mousereset` | Reset the mouse. |
| `pci` | `pci [-bv]` | Dump PCI configuration. |
| `doctype` | `doctype file` | Suggest a troff pipeline. |
| `nroff` | `nroff [opts] files` | `troff -N`. |
| `map` | `map [options] projection` | Draw maps. |
| `0a` | `0a file.s` | MIPS assembler wrapper. |
| `0c` | `0c file.c` | MIPS compiler wrapper. |
| `0l` | `0l objects` | MIPS linker wrapper. |
| `xa` | `xa` | MIPS little-endian assembler wrapper. |
| `xc` | `xc` | MIPS little-endian compiler wrapper. |
| `xl` | `xl` | MIPS little-endian linker wrapper. |

## 8.15 Binary-only and unbuilt commands

| Kind | Commands | Meaning |
|---|---|---|
| Source present, not built | `awk`, `compress`, `eqn`, `troff` | They depended on APE. `sys/src/cmd/mkfile` skips them; the binaries from `boot/getbin` are used. |
| No source in `sys/src/cmd` but used by the tree | `exportfs` (run by `srvfs`, `stats`, `import`), `acid` (debugger) | Available only if the imported CD image provides them. |

To check whether a command is built from this tree, look for `sys/src/cmd/<name>.c`, `<name>.y` or a directory. Anything else in `/amd64/bin` is an imported binary that you cannot rebuild:

```rc
for(f in /$objtype/bin/*){
	n=`{basename $f}
	if(! test -e /sys/src/cmd/$n.c && ! test -e /sys/src/cmd/$n)
		echo $n
}
```
