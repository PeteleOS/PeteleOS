# PeteleOS Phase 1 cleanup

## Kết quả

- Chuyển 32 file `.ms` và 5 file `.html` trong `sys/doc` sang `.txt`; giữ `sys/doc/compiler.txt`. Đã xóa 74 file/tài nguyên không phải `.txt` và dọn thư mục rỗng.
- Xóa toàn bộ các cây: `lib/font`, `lib/face`, `lib/sky`, `lib/cmap`, `lib/dict`, `mail`, `sys/lib/lp`, `dist`, `cfg`, `sys/log`, `sys/lib/dist`, `sys/lib/postscript`, `sys/lib/antiword`, `acme/wiki`, `acme/news`, `acme/mail`, `sys/src/cmd/unix`.
- Giữ nguyên `sys/man`, `sys/lib/man`, `sys/lib/tmac`, `sys/lib/troff`, `lib/ndb`, `sys/lib/wiki` và `sys/src/cmd/venti`.

## Số liệu

| Trạng thái | File | Byte |
|---|---:|---:|
| Trước dọn dẹp | 12.199 | 108.436.153 |
| Sau dọn dẹp | 6.741 | 56.221.060 |
| Giảm | 5.458 | 52.215.093 |

## Kiểm tra

- `python -m py_compile tools/prune_phase1.py`: PASS.
- `sys/doc`: còn 37 file, tất cả là `.txt`, không file rỗng; `compiler.txt` tồn tại. Các bản chuyển từ `.ms` không còn request troff; cụm `.c` trong `sam.txt` là văn bản từ HTML và được giữ.
- Tất cả đường dẫn trong danh sách xóa đã biến mất. Không có diff trong `.github/workflows/ci.yml`, `boot/test`, `boot/qemu`, `boot/mkdirs`, `boot/getbin`, `sys/src/mkfile`, `sys/src/cmd/mkfile`; các cây man/troff được giữ nguyên.
- `git diff --check`: PASS.
- P5 grep còn tham chiếu hoạt động trong `boot/mkdirs` tới `lib/face`, `sys/lib/dist`, `sys/lib/lp`, `sys/lib/postscript`, `sys/src/cmd/unix`; `boot/qemu` vẫn có nhánh tùy chọn `-u9fs`; các makefile của lệnh lp/postscript còn nhắc các thư mục vừa xóa. Không sửa các file này vì chúng nằm trong danh sách cấm sửa. Do đó P5 không đạt điều kiện “kết quả rỗng”.
- Baseline build và cả hai lệnh chạy lại sau dọn dẹp (`./boot/test build`, `./boot/test smoke -amd64`) không chạy tới bước guest: `boot/test` báo `expect: command not found`. Đây là `FAIL-ENV`, không phải BUILD-OK/SMOKE-OK; tiêu chí CI PASS chưa đạt trong môi trường hiện tại.

## Caveat

- `-vga` thiếu dữ liệu font/cmap.
- `-u9fs` không dùng được sau khi xóa `sys/src/cmd/unix` và `cfg`.
- Runtime mail, lp và troff bị suy giảm; dữ liệu acme wiki/news/mail đã bị xóa.
