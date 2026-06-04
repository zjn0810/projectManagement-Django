"""
usage:
        python manage.py sync_shuangseqiu --full #update all history data
        python manage.py sync_shuangseqiu --latest #update latest issue data
"""
from __future__ import annotations

"""
shuangseqiuHistory table creat SQL:

CREATE TABLE shuangseqiuHistory (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',

    issue_no INT UNSIGNED NOT NULL COMMENT '期号，如2003001',

    open_date DATE NOT NULL COMMENT '开奖日期',

    red1 TINYINT UNSIGNED NOT NULL COMMENT '红球1',
    red2 TINYINT UNSIGNED NOT NULL COMMENT '红球2',
    red3 TINYINT UNSIGNED NOT NULL COMMENT '红球3',
    red4 TINYINT UNSIGNED NOT NULL COMMENT '红球4',
    red5 TINYINT UNSIGNED NOT NULL COMMENT '红球5',
    red6 TINYINT UNSIGNED NOT NULL COMMENT '红球6',

    blue TINYINT UNSIGNED NOT NULL COMMENT '蓝球',

    sales_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '销售额',

    jackpot_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '下期一等奖奖池',

    first_prize_count INT UNSIGNED DEFAULT 0 COMMENT '一等奖注数',
    first_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '一等奖奖金',

    second_prize_count INT UNSIGNED DEFAULT 0 COMMENT '二等奖注数',
    second_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '二等奖奖金',

    third_prize_count INT UNSIGNED DEFAULT 0 COMMENT '三等奖注数',
    third_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '三等奖奖金',

    fourth_prize_count INT UNSIGNED DEFAULT 0 COMMENT '四等奖注数',
    fourth_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '四等奖奖金',

    fifth_prize_count INT UNSIGNED DEFAULT 0 COMMENT '五等奖注数',
    fifth_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '五等奖奖金',

    sixth_prize_count INT UNSIGNED DEFAULT 0 COMMENT '六等奖注数',
    sixth_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '六等奖奖金',

    extra_prize_count INT UNSIGNED DEFAULT 0 COMMENT '派奖注数',
    extra_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '派奖奖金',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    UNIQUE KEY uk_issue_no (issue_no),
    INDEX idx_open_date (open_date)
) COMMENT='双色球历史开奖数据表';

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


DEFAULT_SOURCE_URL = "https://data.17500.cn/ssq_asc.txt"
DEFAULT_TABLE_NAME = "shuangseqiuHistory"
MIN_FIELD_COUNT = 31

DB_COLUMNS = [
    "issue_no",
    "open_date",
    "red1",
    "red2",
    "red3",
    "red4",
    "red5",
    "red6",
    "blue",
    "sales_amount",
    "jackpot_amount",
    "first_prize_count",
    "first_prize_amount",
    "second_prize_count",
    "second_prize_amount",
    "third_prize_count",
    "third_prize_amount",
    "fourth_prize_count",
    "fourth_prize_amount",
    "fifth_prize_count",
    "fifth_prize_amount",
    "sixth_prize_count",
    "sixth_prize_amount",
    "extra_prize_count",
    "extra_prize_amount",
]


class DataFormatError(ValueError):
    pass


@dataclass(frozen=True)
class ShuangseqiuHistoryRow:
    issue_no: int
    open_date: date
    red1: int
    red2: int
    red3: int
    red4: int
    red5: int
    red6: int
    blue: int
    sales_amount: int
    jackpot_amount: int
    first_prize_count: int
    first_prize_amount: int
    second_prize_count: int
    second_prize_amount: int
    third_prize_count: int
    third_prize_amount: int
    fourth_prize_count: int
    fourth_prize_amount: int
    fifth_prize_count: int
    fifth_prize_amount: int
    sixth_prize_count: int
    sixth_prize_amount: int
    extra_prize_count: int
    extra_prize_amount: int

    def as_db_params(self) -> Tuple[object, ...]:
        return tuple(getattr(self, column) for column in DB_COLUMNS)


@dataclass(frozen=True)
class ParseResult:
    rows: List[ShuangseqiuHistoryRow]
    errors: List[str]


@dataclass(frozen=True)
class SyncResult:
    total_rows: int
    inserted_rows: int
    updated_rows: int
    parse_errors: int
    mode: str
    dry_run: bool


def download_source_text(
    source_url: str = DEFAULT_SOURCE_URL,
    timeout: int = 30,
    verify_ssl: bool = True,
) -> str:
    request = Request(
        source_url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0 Safari/537.36"
            ),
            "Accept": "text/plain,*/*",
        },
    )
    context = _build_ssl_context(verify_ssl)
    with urlopen(request, timeout=timeout, context=context) as response:
        return response.read().decode("utf-8", errors="replace")


def read_source_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def parse_history_text(text: str, ignore_errors: bool = False) -> ParseResult:
    rows: List[ShuangseqiuHistoryRow] = []
    errors: List[str] = []
    seen_issue_numbers = set()

    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue

        try:
            row = parse_history_line(line, line_number)
            if row.issue_no in seen_issue_numbers:
                raise DataFormatError(f"line {line_number}: duplicate issue_no {row.issue_no}")
            seen_issue_numbers.add(row.issue_no)
            rows.append(row)
        except DataFormatError as exc:
            if not ignore_errors:
                raise
            errors.append(str(exc))

    return ParseResult(rows=rows, errors=errors)


def parse_history_line(line: str, line_number: int = 0) -> ShuangseqiuHistoryRow:
    parts = line.split()
    prefix = f"line {line_number}: " if line_number else ""

    if len(parts) < MIN_FIELD_COUNT:
        raise DataFormatError(
            f"{prefix}expected at least {MIN_FIELD_COUNT} fields, got {len(parts)}"
        )

    try:
        issue_no = _parse_non_negative_int(parts[0], "issue_no")
        open_date = date.fromisoformat(parts[1])
        red_numbers = [
            _parse_non_negative_int(value, f"red{index}")
            for index, value in enumerate(parts[2:8], start=1)
        ]
        blue = _parse_non_negative_int(parts[8], "blue")

        row = ShuangseqiuHistoryRow(
            issue_no=issue_no,
            open_date=open_date,
            red1=red_numbers[0],
            red2=red_numbers[1],
            red3=red_numbers[2],
            red4=red_numbers[3],
            red5=red_numbers[4],
            red6=red_numbers[5],
            blue=blue,
            sales_amount=_parse_non_negative_int(parts[15], "sales_amount"),
            jackpot_amount=_parse_non_negative_int(parts[16], "jackpot_amount"),
            first_prize_count=_parse_non_negative_int(parts[17], "first_prize_count"),
            first_prize_amount=_parse_non_negative_int(parts[18], "first_prize_amount"),
            second_prize_count=_parse_non_negative_int(parts[19], "second_prize_count"),
            second_prize_amount=_parse_non_negative_int(parts[20], "second_prize_amount"),
            third_prize_count=_parse_non_negative_int(parts[21], "third_prize_count"),
            third_prize_amount=_parse_non_negative_int(parts[22], "third_prize_amount"),
            fourth_prize_count=_parse_non_negative_int(parts[23], "fourth_prize_count"),
            fourth_prize_amount=_parse_non_negative_int(parts[24], "fourth_prize_amount"),
            fifth_prize_count=_parse_non_negative_int(parts[25], "fifth_prize_count"),
            fifth_prize_amount=_parse_non_negative_int(parts[26], "fifth_prize_amount"),
            sixth_prize_count=_parse_non_negative_int(parts[27], "sixth_prize_count"),
            sixth_prize_amount=_parse_non_negative_int(parts[28], "sixth_prize_amount"),
            extra_prize_count=_parse_non_negative_int(parts[29], "extra_prize_count"),
            extra_prize_amount=_parse_non_negative_int(parts[30], "extra_prize_amount"),
        )
    except (IndexError, ValueError) as exc:
        raise DataFormatError(f"{prefix}{exc}") from exc

    _validate_balls(row, prefix)
    return row


def sync_all_history(
    source_text: str,
    table_name: str = DEFAULT_TABLE_NAME,
    dry_run: bool = False,
    ignore_errors: bool = False,
) -> SyncResult:
    parse_result = parse_history_text(source_text, ignore_errors=ignore_errors)
    return _sync_rows(
        parse_result.rows,
        table_name=table_name,
        dry_run=dry_run,
        mode="full",
        parse_errors=len(parse_result.errors),
    )


def sync_latest_issue(
    source_text: str,
    table_name: str = DEFAULT_TABLE_NAME,
    dry_run: bool = False,
    ignore_errors: bool = False,
) -> SyncResult:
    parse_result = parse_history_text(source_text, ignore_errors=ignore_errors)
    latest_rows = parse_result.rows[-1:] if parse_result.rows else []
    return _sync_rows(
        latest_rows,
        table_name=table_name,
        dry_run=dry_run,
        mode="latest",
        parse_errors=len(parse_result.errors),
    )


def _sync_rows(
    rows: Sequence[ShuangseqiuHistoryRow],
    table_name: str,
    dry_run: bool,
    mode: str,
    parse_errors: int = 0,
) -> SyncResult:
    if not rows:
        return SyncResult(
            total_rows=0,
            inserted_rows=0,
            updated_rows=0,
            parse_errors=parse_errors,
            mode=mode,
            dry_run=dry_run,
        )

    if connection.vendor != "mysql":
        raise RuntimeError(
            f"default database uses '{connection.vendor}', but shuangseqiu sync requires MySQL"
        )

    existing_issue_numbers = _fetch_existing_issue_numbers(table_name, [row.issue_no for row in rows])
    inserted_rows = sum(1 for row in rows if row.issue_no not in existing_issue_numbers)
    updated_rows = len(rows) - inserted_rows

    if not dry_run:
        quoted_table_name = connection.ops.quote_name(table_name)
        sql = _build_upsert_sql(quoted_table_name)
        params = [row.as_db_params() for row in rows]
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.executemany(sql, params)

    return SyncResult(
        total_rows=len(rows),
        inserted_rows=inserted_rows,
        updated_rows=updated_rows,
        parse_errors=parse_errors,
        mode=mode,
        dry_run=dry_run,
    )


class Command(BaseCommand):
    help = "Sync shuangseqiu history data from 17500 into shuangseqiuHistory."

    def add_arguments(self, parser):
        parser.add_argument(
            "--full",
            action="store_true",
            help="Sync all historical rows from the source file.",
        )
        parser.add_argument(
            "--latest",
            action="store_true",
            help="Sync only the latest issue from the source file. This is the default.",
        )
        parser.add_argument(
            "--source-url",
            default=DEFAULT_SOURCE_URL,
            help=f"Source txt URL. Defaults to {DEFAULT_SOURCE_URL}",
        )
        parser.add_argument(
            "--source-file",
            default="",
            help="Read source data from a local txt file instead of downloading.",
        )
        parser.add_argument(
            "--table",
            default=DEFAULT_TABLE_NAME,
            help=f"Target table name. Defaults to {DEFAULT_TABLE_NAME}.",
        )
        parser.add_argument(
            "--timeout",
            type=int,
            default=30,
            help="Download timeout in seconds.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Parse and compare data without writing to the database.",
        )
        parser.add_argument(
            "--no-verify-ssl",
            action="store_true",
            help="Disable SSL certificate verification when downloading source data.",
        )
        parser.add_argument(
            "--ignore-errors",
            action="store_true",
            help="Skip malformed source lines instead of aborting.",
        )

    def handle(self, *args, **options):
        if options["full"] and options["latest"]:
            raise CommandError("Use only one of --full or --latest.")

        mode = "full" if options["full"] else "latest"

        try:
            if options["source_file"]:
                source_text = read_source_file(options["source_file"])
                source_label = options["source_file"]
            else:
                source_text = download_source_text(
                    options["source_url"],
                    timeout=options["timeout"],
                    verify_ssl=not options["no_verify_ssl"],
                )
                source_label = options["source_url"]

            if mode == "full":
                result = sync_all_history(
                    source_text,
                    table_name=options["table"],
                    dry_run=options["dry_run"],
                    ignore_errors=options["ignore_errors"],
                )
            else:
                result = sync_latest_issue(
                    source_text,
                    table_name=options["table"],
                    dry_run=options["dry_run"],
                    ignore_errors=options["ignore_errors"],
                )
        except ImproperlyConfigured as exc:
            if "MySQLdb" in str(exc):
                raise CommandError(
                    "MySQL driver is missing. Install mysqlclient, or install PyMySQL "
                    "and call pymysql.install_as_MySQLdb() before Django loads the MySQL backend."
                ) from exc
            raise CommandError(str(exc)) from exc
        except Exception as exc:
            raise CommandError(str(exc)) from exc

        dry_run_text = "DRY RUN " if result.dry_run else ""
        self.stdout.write(
            self.style.SUCCESS(
                f"{dry_run_text}{result.mode} sync from {source_label}; "
                f"rows={result.total_rows}, insert={result.inserted_rows}, "
                f"update={result.updated_rows}, parse_errors={result.parse_errors}"
            )
        )


def _parse_non_negative_int(raw_value: str, field_name: str) -> int:
    value = int(raw_value)
    if value < 0:
        raise ValueError(f"{field_name} must be non-negative")
    return value


def _build_ssl_context(verify_ssl: bool) -> ssl.SSLContext:
    if not verify_ssl:
        return ssl._create_unverified_context()

    try:
        import certifi
    except ImportError:
        return ssl.create_default_context()

    return ssl.create_default_context(cafile=certifi.where())


def _validate_balls(row: ShuangseqiuHistoryRow, prefix: str) -> None:
    reds = [row.red1, row.red2, row.red3, row.red4, row.red5, row.red6]
    invalid_reds = [number for number in reds if number < 1 or number > 33]
    if invalid_reds:
        raise DataFormatError(f"{prefix}red ball out of range 1-33: {invalid_reds}")
    if len(set(reds)) != 6:
        raise DataFormatError(f"{prefix}red balls must be unique: {reds}")
    if row.blue < 1 or row.blue > 16:
        raise DataFormatError(f"{prefix}blue ball out of range 1-16: {row.blue}")


def _fetch_existing_issue_numbers(table_name: str, issue_numbers: Iterable[int]) -> set:
    existing_issue_numbers = set()
    issue_numbers = list(issue_numbers)
    quoted_table_name = connection.ops.quote_name(table_name)

    with connection.cursor() as cursor:
        for chunk in _chunks(issue_numbers, 1000):
            placeholders = ", ".join(["%s"] * len(chunk))
            cursor.execute(
                f"SELECT issue_no FROM {quoted_table_name} WHERE issue_no IN ({placeholders})",
                chunk,
            )
            existing_issue_numbers.update(row[0] for row in cursor.fetchall())

    return existing_issue_numbers


def _build_upsert_sql(quoted_table_name: str) -> str:
    column_sql = ", ".join(DB_COLUMNS)
    placeholders = ", ".join(["%s"] * len(DB_COLUMNS))
    update_columns = [column for column in DB_COLUMNS if column != "issue_no"]
    update_sql = ", ".join(f"{column}=VALUES({column})" for column in update_columns)
    return (
        f"INSERT INTO {quoted_table_name} ({column_sql}) "
        f"VALUES ({placeholders}) "
        f"ON DUPLICATE KEY UPDATE {update_sql}"
    )


def _chunks(values: Sequence[int], size: int) -> Iterable[Sequence[int]]:
    for index in range(0, len(values), size):
        yield values[index : index + size]
