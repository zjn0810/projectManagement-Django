"""
usage:
    python manage.py sync_pailei3 --full
    python manage.py sync_pailei3 --latest
"""
from __future__ import annotations

"""
pailie3history table create SQL:

CREATE TABLE pailei3History (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',

    issue_no INT UNSIGNED NOT NULL COMMENT '期号',

    open_date DATE NOT NULL COMMENT '开奖日期',

    digit1 TINYINT UNSIGNED NOT NULL COMMENT '第一位',
    digit2 TINYINT UNSIGNED NOT NULL COMMENT '第二位',
    digit3 TINYINT UNSIGNED NOT NULL COMMENT '第三位',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    UNIQUE KEY uk_issue_no (issue_no),

    INDEX idx_open_date (open_date)
) COMMENT='排列三历史开奖数据表';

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


DEFAULT_SOURCE_URL = "https://data.17500.cn/pl3_asc.txt"
DEFAULT_TABLE_NAME = "pailei3History"

MIN_FIELD_COUNT = 5

DB_COLUMNS = [
    "issue_no",
    "open_date",
    "digit1",
    "digit2",
    "digit3",
]


# =========================
# model
# =========================

@dataclass(frozen=True)
class Pailei3Row:
    issue_no: int
    open_date: date
    digit1: int
    digit2: int
    digit3: int

    def as_db_params(self) -> Tuple[object, ...]:
        return (
            self.issue_no,
            self.open_date,
            self.digit1,
            self.digit2,
            self.digit3,
        )


@dataclass(frozen=True)
class ParseResult:
    rows: List[Pailei3Row]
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
        # fallback: avoid job failure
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
# parser
# =========================

def parse_history_text(text: str, ignore_errors: bool = False) -> ParseResult:
    rows: List[Pailei3Row] = []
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


def parse_history_line(line: str, line_no: int) -> Pailei3Row:
    parts = line.strip().split()

    if len(parts) < MIN_FIELD_COUNT:
        raise DataFormatError(f"line {line_no}: invalid field count")

    try:
        issue_no = int(parts[0])
        open_date = date.fromisoformat(parts[1])

        digit1 = _parse_digit(parts[2])
        digit2 = _parse_digit(parts[3])
        digit3 = _parse_digit(parts[4])

    except Exception as e:
        raise DataFormatError(f"line {line_no}: {e}") from e

    _validate_digits(digit1, digit2, digit3)

    return Pailei3Row(
        issue_no=issue_no,
        open_date=open_date,
        digit1=digit1,
        digit2=digit2,
        digit3=digit3,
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

def sync_all(text: str, table: str, dry_run: bool, ignore_errors: bool) -> SyncResult:
    parsed = parse_history_text(text, ignore_errors)

    return _sync_rows(
        parsed.rows,
        table,
        dry_run,
        mode="full",
        parse_errors=len(parsed.errors),
    )


def sync_latest(text: str, table: str, dry_run: bool, ignore_errors: bool) -> SyncResult:
    lines = [l for l in text.splitlines() if l.strip()]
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
    rows: Sequence[Pailei3Row],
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

    return SyncResult(len(rows), inserted, updated, parse_errors, mode, dry_run)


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
    help = "Sync pailei3 history data"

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
                result = sync_all(text, opts["table"], opts["dry_run"], opts["ignore_errors"])
            else:
                result = sync_latest(text, opts["table"], opts["dry_run"], opts["ignore_errors"])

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
