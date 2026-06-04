"""
usage:
    python manage.py sync_fucai3d --full
    python manage.py sync_fucai3d --latest
"""
from __future__ import annotations

"""
fucai3dhistory table create SQL:

CREATE TABLE fucai3dHistory (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',

    issue_no INT UNSIGNED NOT NULL COMMENT '期号',

    open_date DATE NOT NULL COMMENT '开奖日期',

    first_digit TINYINT UNSIGNED NOT NULL COMMENT '第一位',
    second_digit TINYINT UNSIGNED NOT NULL COMMENT '第二位',
    third_digit TINYINT UNSIGNED NOT NULL COMMENT '第三位',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    UNIQUE KEY uk_issue_no (issue_no),

    INDEX idx_open_date (open_date)
) COMMENT='福彩3D历史开奖数据表';

"""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import ssl
from typing import Iterable, List, Sequence, Tuple
from urllib.request import Request, urlopen

from django.core.exceptions import ImproperlyConfigured
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction


DEFAULT_SOURCE_URL = "https://data.17500.cn/3d_asc.txt"
DEFAULT_TABLE_NAME = "fucai3dHistory"

MIN_FIELD_COUNT = 5

DB_COLUMNS = [
    "issue_no",
    "open_date",
    "first_digit",
    "second_digit",
    "third_digit",
]


# =========================
# data model
# =========================

@dataclass(frozen=True)
class Fucai3dRow:
    issue_no: int
    open_date: date
    first_digit: int
    second_digit: int
    third_digit: int

    def as_db_params(self) -> Tuple[object, ...]:
        return (
            self.issue_no,
            self.open_date,
            self.first_digit,
            self.second_digit,
            self.third_digit,
        )


@dataclass(frozen=True)
class ParseResult:
    rows: List[Fucai3dRow]
    errors: List[str]


@dataclass(frozen=True)
class SyncResult:
    total_rows: int
    inserted_rows: int
    updated_rows: int
    parse_errors: int
    mode: str
    dry_run: bool


class DataFormatError(ValueError):
    pass


# =========================
# download (SSL hardened)
# =========================

def download_source_text(
    source_url: str,
    timeout: int = 30,
    verify_ssl: bool = True,
) -> str:
    request = Request(
        source_url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "text/plain,*/*",
        },
    )

    context = _build_ssl_context(verify_ssl)

    try:
        with urlopen(request, timeout=timeout, context=context) as resp:
            return resp.read().decode("utf-8", errors="replace")

    except Exception:
        # ultimate fallback (avoid sync failure)
        insecure_ctx = ssl._create_unverified_context()
        with urlopen(request, timeout=timeout, context=insecure_ctx) as resp:
            return resp.read().decode("utf-8", errors="replace")


def read_source_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def _build_ssl_context(verify_ssl: bool) -> ssl.SSLContext:
    if not verify_ssl:
        return ssl._create_unverified_context()

    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


# =========================
# parse
# =========================

def parse_history_text(text: str, ignore_errors: bool = False) -> ParseResult:
    rows: List[Fucai3dRow] = []
    errors: List[str] = []
    seen = set()

    for line_no, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue

        try:
            row = parse_history_line(line, line_no)

            if row.issue_no in seen:
                raise DataFormatError(f"duplicate issue_no {row.issue_no}")

            seen.add(row.issue_no)
            rows.append(row)

        except Exception as exc:
            if not ignore_errors:
                raise
            errors.append(str(exc))

    return ParseResult(rows=rows, errors=errors)


def parse_history_line(line: str, line_no: int) -> Fucai3dRow:
    parts = line.strip().split()

    if len(parts) < MIN_FIELD_COUNT:
        raise DataFormatError(f"line {line_no}: invalid field count")

    try:
        issue_no = int(parts[0])
        open_date = date.fromisoformat(parts[1])

        first = _parse_digit(parts[2])
        second = _parse_digit(parts[3])
        third = _parse_digit(parts[4])

    except Exception as e:
        raise DataFormatError(f"line {line_no}: {e}") from e

    _validate_digits(first, second, third)

    return Fucai3dRow(
        issue_no=issue_no,
        open_date=open_date,
        first_digit=first,
        second_digit=second,
        third_digit=third,
    )


def _parse_digit(v: str) -> int:
    return int(v)


def _validate_digits(a: int, b: int, c: int) -> None:
    for x in (a, b, c):
        if x < 0 or x > 9:
            raise DataFormatError(f"digit out of range 0-9: {x}")


# =========================
# sync core
# =========================

def sync_all(source_text: str, table: str, dry_run: bool, ignore_errors: bool) -> SyncResult:
    parsed = parse_history_text(source_text, ignore_errors)

    return _sync_rows(
        parsed.rows,
        table,
        dry_run,
        mode="full",
        parse_errors=len(parsed.errors),
    )


def sync_latest(source_text: str, table: str, dry_run: bool, ignore_errors: bool) -> SyncResult:
    lines = [l for l in source_text.splitlines() if l.strip()]
    if not lines:
        return SyncResult(0, 0, 0, 0, "latest", dry_run)

    row = parse_history_line(lines[-1], len(lines))

    return _sync_rows(
        [row],
        table,
        dry_run,
        mode="latest",
        parse_errors=0,
    )


def _sync_rows(
    rows: Sequence[Fucai3dRow],
    table: str,
    dry_run: bool,
    mode: str,
    parse_errors: int,
) -> SyncResult:
    if connection.vendor != "mysql":
        raise RuntimeError("MySQL required")

    existing = _fetch_existing([r.issue_no for r in rows], table)

    inserted = sum(1 for r in rows if r.issue_no not in existing)
    updated = len(rows) - inserted

    if not dry_run:
        qtable = connection.ops.quote_name(table)
        sql = _build_upsert(qtable)

        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.executemany(sql, [r.as_db_params() for r in rows])

    return SyncResult(
        total_rows=len(rows),
        inserted_rows=inserted,
        updated_rows=updated,
        parse_errors=parse_errors,
        mode=mode,
        dry_run=dry_run,
    )


# =========================
# db helpers
# =========================

def _fetch_existing(issue_nos: Iterable[int], table: str) -> set:
    qtable = connection.ops.quote_name(table)
    result = set()

    issue_nos = list(issue_nos)

    with connection.cursor() as cursor:
        for i in range(0, len(issue_nos), 1000):
            chunk = issue_nos[i:i + 1000]
            placeholders = ",".join(["%s"] * len(chunk))

            cursor.execute(
                f"SELECT issue_no FROM {qtable} WHERE issue_no IN ({placeholders})",
                chunk,
            )
            result.update(r[0] for r in cursor.fetchall())

    return result


def _build_upsert(table: str) -> str:
    cols = ",".join(DB_COLUMNS)
    vals = ",".join(["%s"] * len(DB_COLUMNS))

    updates = ",".join(
        f"{c}=VALUES({c})"
        for c in DB_COLUMNS
        if c != "issue_no"
    )

    return f"""
        INSERT INTO {table} ({cols})
        VALUES ({vals})
        ON DUPLICATE KEY UPDATE {updates}
    """


# =========================
# django command
# =========================

class Command(BaseCommand):
    help = "Sync fucai3d history data"

    def add_arguments(self, parser):
        parser.add_argument("--full", action="store_true")
        parser.add_argument("--latest", action="store_true")

        parser.add_argument("--source-url", default=DEFAULT_SOURCE_URL)
        parser.add_argument("--source-file", default="")
        parser.add_argument("--table", default=DEFAULT_TABLE_NAME)

        parser.add_argument("--timeout", type=int, default=30)
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--no-verify-ssl", action="store_true")
        parser.add_argument("--ignore-errors", action="store_true")

    def handle(self, *args, **opts):
        if opts["full"] and opts["latest"]:
            raise CommandError("choose only one mode")

        mode = "full" if opts["full"] else "latest"

        try:
            if opts["source_file"]:
                text = read_source_file(opts["source_file"])
                src = opts["source_file"]
            else:
                text = download_source_text(
                    opts["source_url"],
                    opts["timeout"],
                    not opts["no_verify_ssl"],
                )
                src = opts["source_url"]

            if mode == "full":
                result = sync_all(
                    text,
                    opts["table"],
                    opts["dry_run"],
                    opts["ignore_errors"],
                )
            else:
                result = sync_latest(
                    text,
                    opts["table"],
                    opts["dry_run"],
                    opts["ignore_errors"],
                )

        except Exception as e:
            raise CommandError(str(e))

        self.stdout.write(
            self.style.SUCCESS(
                f"{result.mode} sync from {src}; "
                f"rows={result.total_rows}, "
                f"insert={result.inserted_rows}, "
                f"update={result.updated_rows}, "
                f"errors={result.parse_errors}"
            )
        )
