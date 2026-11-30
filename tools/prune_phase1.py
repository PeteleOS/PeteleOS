#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
from html.parser import HTMLParser
import re
import shutil
import sys
from pathlib import Path


try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass


DELETE_PATHS = [
    "lib/font",
    "lib/face",
    "lib/sky",
    "lib/cmap",
    "lib/dict",
    "mail",
    "sys/lib/lp",
    "dist",
    "cfg",
    "sys/log",
    "sys/lib/dist",
    "sys/lib/postscript",
    "sys/lib/antiword",
    "acme/wiki",
    "acme/news",
    "acme/mail",
    "sys/src/cmd/unix",
]

KEEP_PATHS = [
    "sys/man",
    "sys/lib/man",
    "sys/lib/tmac",
    "sys/lib/troff",
    "lib/ndb",
    "sys/lib/wiki",
    "sys/src/cmd/venti",
    "boot",
    ".github",
]

REPORT = Path("tools/PRUNE-PHASE1.csv")
BLOCK_TAGS = {
    "p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5",
    "h6", "pre", "blockquote",
}


class ReadableHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style"}:
            self.skip_depth += 1
        if self.skip_depth == 0 and tag.lower() in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style"} and self.skip_depth:
            self.skip_depth -= 1
        if self.skip_depth == 0 and tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip_depth == 0:
            self.parts.append(data)


def _normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[\t\f\v ]+", " ", line).strip() for line in text.split("\n")]
    result: list[str] = []
    blank = False
    for line in lines:
        if not line:
            if result and not blank:
                result.append("")
            blank = True
        else:
            result.append(line)
            blank = False
    while result and not result[-1]:
        result.pop()
    return "\n".join(result) + ("\n" if result else "")


def _convert_ms(source: str) -> str:
    kept: list[str] = []
    for line in source.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = re.sub(r"\\f(?:\[[^]]*\]|\([^\n]{2}|.)", "", line)
        line = re.sub(r"\\s(?:[+-]?\d+|\[[^]]*\])", "", line)
        line = line.replace(r"\&", "")
        for escape, char in {
            r"\(em": "—",
            r"\(en": "–",
            r"\(lq": "“",
            r"\(rq": "”",
            r"\(aq": "‘",
            r"\(dq": '"',
        }.items():
            line = line.replace(escape, char)
        if line.lstrip().startswith((".", "'")):
            continue
        kept.append(line)
    return _normalize_text("\n".join(kept))


def _convert_html(source: str) -> str:
    parser = ReadableHTML()
    parser.feed(source)
    parser.close()
    return _normalize_text("".join(parser.parts))


def _doc_plan(root: Path) -> list[dict[str, object]]:
    if not root.exists():
        return []
    files = sorted((p for p in root.rglob("*") if p.is_file()), key=lambda p: p.as_posix().lower())
    reserved = {p.resolve() for p in files}
    rows: list[dict[str, object]] = []
    for path in files:
        ext = path.suffix.lower()
        size = path.stat().st_size
        if ext in {".ms", ".html"}:
            target = path.with_suffix(".txt")
            if target.resolve() in reserved:
                target = path.with_name(path.stem + "-" + ext[1:] + ".txt")
            suffix = 2
            while target.resolve() in reserved:
                target = path.with_name(path.stem + "-" + ext[1:] + f"-{suffix}.txt")
                suffix += 1
            reserved.add(target.resolve())
            rows.append({
                "path": path.as_posix(), "action": "convert", "files": 1,
                "bytes": size, "reason": f"{ext[1:]} -> {target.relative_to(root.parent).as_posix()}",
                "source": path, "target": target,
            })
        elif ext == ".txt":
            rows.append({"path": path.as_posix(), "action": "keep", "files": 1,
                         "bytes": size, "reason": "sys/doc text document"})
        else:
            rows.append({"path": path.as_posix(), "action": "delete", "files": 1,
                         "bytes": size, "reason": "non-text sys/doc resource"})
    return rows


def _tree_counts(path: Path) -> tuple[int, int]:
    if path.is_file():
        return 1, path.stat().st_size
    if not path.is_dir():
        return 0, 0
    count = 0
    size = 0
    for item in path.rglob("*"):
        if item.is_file():
            count += 1
            try:
                size += item.stat().st_size
            except OSError:
                pass
    return count, size


def _delete_plan(paths: list[str]) -> list[dict[str, object]]:
    rows = []
    for raw in paths:
        path = Path(raw)
        files, size = _tree_counts(path)
        rows.append({"path": path.as_posix(), "action": "delete" if path.exists() else "keep",
                     "files": files, "bytes": size,
                     "reason": "requested non-build-closure tree" if path.exists() else "already absent"})
    return rows


def _write_report(rows: list[dict[str, object]], *, append: bool = False) -> None:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    merged: dict[str, dict[str, object]] = {}
    if append and REPORT.exists():
        with REPORT.open(newline="", encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                merged[row["path"]] = row
    for row in rows:
        merged[str(row["path"])] = row
    with REPORT.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["path", "action", "files", "bytes", "reason"])
        for row in merged.values():
            writer.writerow([row["path"], row["action"], row["files"], row["bytes"], row["reason"]])


def _print_report(rows: list[dict[str, object]]) -> None:
    path_width = max([4] + [len(str(row["path"])) for row in rows])
    print(f"{'path':{path_width}} {'action':8} {'files':>7} {'bytes':>12} reason")
    for row in rows:
        print(f"{str(row['path']):{path_width}} {str(row['action']):8.8} {int(row['files']):7d} "
              f"{int(row['bytes']):12d} {row['reason']}")


def convert_docs(root: Path = Path("sys/doc")) -> list[dict[str, object]]:
    rows = _doc_plan(root)
    for row in rows:
        action = row["action"]
        if action == "convert":
            source = Path(row["source"])
            target = Path(row["target"])
            raw = source.read_text(encoding="utf-8", errors="replace")
            converted = _convert_ms(raw) if source.suffix.lower() == ".ms" else _convert_html(raw)
            target.write_text(converted, encoding="utf-8", newline="\n")
            source.unlink()
            row["reason"] = f"converted UTF-8 LF to {target.as_posix()}"
            print(f"CONVERT {source.as_posix()} -> {target.as_posix()} ({row['bytes']} bytes)")
        elif action == "delete":
            path = Path(row["path"])
            path.unlink()
            print(f"DELETE  {path.as_posix()} ({row['bytes']} bytes; non-text sys/doc resource)")
    if root.exists():
        for directory in sorted((p for p in root.rglob("*") if p.is_dir()),
                                key=lambda p: len(p.parts), reverse=True):
            try:
                directory.rmdir()
            except OSError:
                pass
    _print_report(rows)
    _write_report(rows, append=True)
    return rows


def delete_paths(paths: list[str]) -> list[dict[str, object]]:
    rows = _delete_plan(paths)
    for row in rows:
        path = Path(str(row["path"]))
        if not path.exists():
            print(f"KEEP    {path.as_posix()} (already absent)")
        elif path.is_dir():
            shutil.rmtree(path)
            print(f"DELETE  {path.as_posix()} ({row['files']} files, {row['bytes']} bytes)")
        else:
            path.unlink()
            print(f"DELETE  {path.as_posix()} ({row['bytes']} bytes)")
    _print_report(rows)
    _write_report(rows, append=True)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan and apply the Phase 1 cleanup")
    parser.add_argument("--apply", action="store_true", help="perform the planned changes")
    parser.add_argument("--dry-run", action="store_true", help="show the plan without changing files")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--convert-only", action="store_true", help="apply only sys/doc conversion")
    modes.add_argument("--delete-only", action="store_true", help="apply only listed tree deletions")
    args = parser.parse_args()

    doc_rows = _doc_plan(Path("sys/doc"))
    delete_rows = _delete_plan(DELETE_PATHS)
    for path in KEEP_PATHS:
        count, size = _tree_counts(Path(path))
        delete_rows.append({"path": path, "action": "keep", "files": count, "bytes": size,
                            "reason": "explicitly protected by request"})

    if not args.apply:
        rows = doc_rows + delete_rows
        _print_report(rows)
        _write_report(rows)
        return 0

    do_convert = not args.delete_only
    do_delete = not args.convert_only
    if do_convert:
        convert_docs()
    if do_delete:
        delete_paths(DELETE_PATHS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
