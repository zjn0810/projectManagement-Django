"""
usage:
        python manage.py sync_daletou --full     # update all history data
        python manage.py sync_daletou --latest  # update latest issue data
"""
from __future__ import annotations

"""
daletouHistory table create SQL:

CREATE TABLE daletouHistory (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',

    issue_no INT UNSIGNED NOT NULL COMMENT '期号',

    open_date DATE NOT NULL COMMENT '开奖日期',

    -- 前区号码
    front1 TINYINT UNSIGNED NOT NULL COMMENT '前区1号',
    front2 TINYINT UNSIGNED NOT NULL COMMENT '前区2号',
    front3 TINYINT UNSIGNED NOT NULL COMMENT '前区3号',
    front4 TINYINT UNSIGNED NOT NULL COMMENT '前区4号',
    front5 TINYINT UNSIGNED NOT NULL COMMENT '前区5号',

    -- 后区号码
    back1 TINYINT UNSIGNED NOT NULL COMMENT '后区1号',
    back2 TINYINT UNSIGNED NOT NULL COMMENT '后区2号',

    -- 销售及奖池
    sales_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期销售额',
    jackpot_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '下期奖池',

    -- 一等奖
    first_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期一等奖注数',
    first_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期一等奖奖金',

    first_prize_extra_count INT UNSIGNED DEFAULT 0 COMMENT '本期一等奖追加注数',
    first_prize_extra_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期一等奖追加奖金',

    -- 二等奖
    second_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期二等奖注数',
    second_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期二等奖奖金',

    second_prize_extra_count INT UNSIGNED DEFAULT 0 COMMENT '本期二等奖追加注数',
    second_prize_extra_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期二等奖追加奖金',

    -- 三等奖
    third_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期三等奖注数',
    third_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期三等奖奖金',

    third_prize_extra_count INT UNSIGNED DEFAULT 0 COMMENT '本期三等奖追加注数',
    third_prize_extra_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期三等奖追加奖金',

    -- 四等奖
    fourth_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期四等奖注数',
    fourth_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期四等奖奖金',

    -- 五等奖
    fifth_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期五等奖注数',
    fifth_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期五等奖奖金',

    fifth_prize_extra_count INT UNSIGNED DEFAULT 0 COMMENT '本期五等奖追加注数',
    fifth_prize_extra_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期五等奖追加奖金',

    -- 六等奖
    sixth_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期六等奖注数',
    sixth_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期六等奖奖金',

    sixth_prize_extra_count INT UNSIGNED DEFAULT 0 COMMENT '本期六等奖追加注数',
    sixth_prize_extra_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期六等奖追加奖金',

    -- 七等奖
    seventh_prize_count INT UNSIGNED DEFAULT 0 COMMENT '本期七等奖注数',
    seventh_prize_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期七等奖奖金',

    seventh_prize_extra_count INT UNSIGNED DEFAULT 0 COMMENT '本期七等奖追加注数',
    seventh_prize_extra_amount BIGINT UNSIGNED DEFAULT 0 COMMENT '本期七等奖追加奖金',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

    -- 唯一期号索引
    UNIQUE KEY uk_issue_no (issue_no),

    -- 开奖日期索引
    INDEX idx_open_date (open_date)

) COMMENT='大乐透历史开奖数据表';

"""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re
import ssl
from typing import Iterable, List, Sequence, Tuple
from urllib.request import Request, urlopen

from django.core.exceptions import ImproperlyConfigured
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction


DEFAULT_SOURCE_URL = "https://data.17500.cn/dlt2_asc.txt"
DEFAULT_TABLE_NAME = "daletouHistory"

MIN_FIELD_COUNT = 33

DB_COLUMNS = [
    "issue_no",
    "open_date",

    "front1",
    "front2",
    "front3",
    "front4",
    "front5",

    "back1",
    "back2",

    "sales_amount",
    "jackpot_amount",

    "first_prize_count",
    "first_prize_amount",

    "first_prize_extra_count",
    "first_prize_extra_amount",

    "second_prize_count",
    "second_prize_amount",

    "second_prize_extra_count",
    "second_prize_extra_amount",

    "third_prize_count",
    "third_prize_amount",

    "third_prize_extra_count",
    "third_prize_extra_amount",

    "fourth_prize_count",
    "fourth_prize_amount",

    "fifth_prize_count",
    "fifth_prize_amount",

    "fifth_prize_extra_count",
    "fifth_prize_extra_amount",

    "sixth_prize_count",
    "sixth_prize_amount",

    "sixth_prize_extra_count",
    "sixth_prize_extra_amount",

    "seventh_prize_count",
    "seventh_prize_amount",

    "seventh_prize_extra_count",
    "seventh_prize_extra_amount",
]


class DataFormatError(ValueError):
    pass


@dataclass(frozen=True)
class DaletouHistoryRow:
    issue_no: int
    open_date: date

    front1: int
    front2: int
    front3: int
    front4: int
    front5: int

    back1: int
    back2: int

    sales_amount: int
    jackpot_amount: int

    first_prize_count: int
    first_prize_amount: int

    first_prize_extra_count: int
    first_prize_extra_amount: int

    second_prize_count: int
    second_prize_amount: int

    second_prize_extra_count: int
    second_prize_extra_amount: int

    third_prize_count: int
    third_prize_amount: int

    third_prize_extra_count: int
    third_prize_extra_amount: int

    fourth_prize_count: int
    fourth_prize_amount: int

    fifth_prize_count: int
    fifth_prize_amount: int

    fifth_prize_extra_count: int
    fifth_prize_extra_amount: int

    sixth_prize_count: int
    sixth_prize_amount: int

    sixth_prize_extra_count: int
    sixth_prize_extra_amount: int

    seventh_prize_count: int
    seventh_prize_amount: int

    seventh_prize_extra_count: int
    seventh_prize_extra_amount: int

    def as_db_params(self) -> Tuple[object, ...]:
        return tuple(getattr(self, column) for column in DB_COLUMNS)


@dataclass(frozen=True)
class ParseResult:
    rows: List[DaletouHistoryRow]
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
    rows: List[DaletouHistoryRow] = []
    errors: List[str] = []

    seen_issue_numbers = set()

    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue

        try:
            row = parse_history_line(line, line_number)

            if row.issue_no in seen_issue_numbers:
                raise DataFormatError(
                    f"line {line_number}: duplicate issue_no {row.issue_no}"
                )

            seen_issue_numbers.add(row.issue_no)

            rows.append(row)

        except DataFormatError as exc:
            if not ignore_errors:
                raise

            errors.append(str(exc))

    return ParseResult(rows=rows, errors=errors)


def parse_history_line(
    line: str,
    line_number: int = 0,
) -> DaletouHistoryRow:
    parts = line.strip().split()

    prefix = f"line {line_number}: " if line_number else ""

    if len(parts) < MIN_FIELD_COUNT:
        raise DataFormatError(
            f"{prefix}expected at least "
            f"{MIN_FIELD_COUNT} fields, got {len(parts)}"
        )

    try:
        issue_no = _parse_non_negative_int(parts[0], "issue_no")

        open_date = date.fromisoformat(parts[1])

        front_numbers = [
            _parse_non_negative_int(value, f"front{index}")
            for index, value in enumerate(parts[2:7], start=1)
        ]

        back_numbers = [
            _parse_non_negative_int(value, f"back{index}")
            for index, value in enumerate(parts[7:9], start=1)
        ]

        row = DaletouHistoryRow(
            issue_no=issue_no,
            open_date=open_date,

            front1=front_numbers[0],
            front2=front_numbers[1],
            front3=front_numbers[2],
            front4=front_numbers[3],
            front5=front_numbers[4],

            back1=back_numbers[0],
            back2=back_numbers[1],

            sales_amount=_parse_non_negative_int(parts[9], "sales_amount"),
            jackpot_amount=_parse_non_negative_int(parts[10], "jackpot_amount"),

            first_prize_count=_parse_non_negative_int(parts[11], "first_prize_count"),
            first_prize_amount=_parse_non_negative_int(parts[12], "first_prize_amount"),

            second_prize_count=_parse_non_negative_int(parts[13], "second_prize_count"),
            second_prize_amount=_parse_non_negative_int(parts[14], "second_prize_amount"),

            third_prize_count=_parse_non_negative_int(parts[15], "third_prize_count"),
            third_prize_amount=_parse_non_negative_int(parts[16], "third_prize_amount"),

            fourth_prize_count=_parse_non_negative_int(parts[17], "fourth_prize_count"),
            fourth_prize_amount=_parse_non_negative_int(parts[18], "fourth_prize_amount"),

            fifth_prize_count=_parse_non_negative_int(parts[19], "fifth_prize_count"),
            fifth_prize_amount=_parse_non_negative_int(parts[20], "fifth_prize_amount"),

            sixth_prize_count=_parse_non_negative_int(parts[21], "sixth_prize_count"),
            sixth_prize_amount=_parse_non_negative_int(parts[22], "sixth_prize_amount"),

            seventh_prize_count=_parse_non_negative_int(parts[23], "seventh_prize_count"),
            seventh_prize_amount=_parse_non_negative_int(parts[24], "seventh_prize_amount"),

            first_prize_extra_count=_safe_parse(parts, 29, "first_prize_extra_count"),
            first_prize_extra_amount=_safe_parse(parts, 30, "first_prize_extra_amount"),

            second_prize_extra_count=_safe_parse(parts, 31, "second_prize_extra_count"),
            second_prize_extra_amount=_safe_parse(parts, 32, "second_prize_extra_amount"),

            third_prize_extra_count=0,
            third_prize_extra_amount=0,

            fifth_prize_extra_count=0,
            fifth_prize_extra_amount=0,

            sixth_prize_extra_count=0,
            sixth_prize_extra_amount=0,

            seventh_prize_extra_count=0,
            seventh_prize_extra_amount=0,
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
    parse_result = parse_history_text(
        source_text,
        ignore_errors=ignore_errors,
    )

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
    lines = [line for line in source_text.splitlines() if line.strip()]

    if not lines:
        return SyncResult(
            total_rows=0,
            inserted_rows=0,
            updated_rows=0,
            parse_errors=0,
            mode="latest",
            dry_run=dry_run,
        )

    try:
        row = parse_history_line(lines[-1], line_number=len(lines))
        rows = [row]
        parse_errors = 0

    except DataFormatError as exc:
        if not ignore_errors:
            raise

        rows = []
        parse_errors = 1

    return _sync_rows(
        rows,
        table_name=table_name,
        dry_run=dry_run,
        mode="latest",
        parse_errors=parse_errors,
    )


def _sync_rows(
    rows: Sequence[DaletouHistoryRow],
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
            f"default database uses '{connection.vendor}', "
            f"but daletou sync requires MySQL"
        )

    _validate_table_name(table_name)

    existing_issue_numbers = _fetch_existing_issue_numbers(
        table_name,
        [row.issue_no for row in rows],
    )

    inserted_rows = sum(
        1
        for row in rows
        if row.issue_no not in existing_issue_numbers
    )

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
    help = "Sync daletou history data from 17500 into daletouHistory."

    def add_arguments(self, parser):
        parser.add_argument(
            "--full",
            action="store_true",
            help="Sync all historical rows from source file.",
        )

        parser.add_argument(
            "--latest",
            action="store_true",
            help="Sync latest issue only.",
        )

        parser.add_argument(
            "--source-url",
            default=DEFAULT_SOURCE_URL,
            help=f"Source txt URL. Defaults to {DEFAULT_SOURCE_URL}",
        )

        parser.add_argument(
            "--source-file",
            default="",
            help="Read source data from local file.",
        )

        parser.add_argument(
            "--table",
            default=DEFAULT_TABLE_NAME,
            help=f"Target table name. Defaults to {DEFAULT_TABLE_NAME}",
        )

        parser.add_argument(
            "--timeout",
            type=int,
            default=30,
            help="Download timeout seconds.",
        )

        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Parse without database write.",
        )

        parser.add_argument(
            "--no-verify-ssl",
            action="store_true",
            help="Disable SSL verify.",
        )

        parser.add_argument(
            "--ignore-errors",
            action="store_true",
            help="Skip malformed lines.",
        )

    def handle(self, *args, **options):
        if options["full"] and options["latest"]:
            raise CommandError(
                "Use only one of --full or --latest."
            )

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
                    "MySQL driver missing. "
                    "Install mysqlclient or PyMySQL."
                ) from exc

            raise CommandError(str(exc)) from exc

        except Exception as exc:
            raise CommandError(str(exc)) from exc

        dry_run_text = "DRY RUN " if result.dry_run else ""

        self.stdout.write(
            self.style.SUCCESS(
                f"{dry_run_text}"
                f"{result.mode} sync from {source_label}; "
                f"rows={result.total_rows}, "
                f"insert={result.inserted_rows}, "
                f"update={result.updated_rows}, "
                f"parse_errors={result.parse_errors}"
            )
        )


def _parse_non_negative_int(
    raw_value: str,
    field_name: str,
) -> int:
    value = int(raw_value)

    if value < 0:
        raise ValueError(
            f"{field_name} must be non-negative"
        )

    return value


def _safe_parse(
    parts: Sequence[str],
    index: int,
    field_name: str,
    default: int = 0,
) -> int:
    if index >= len(parts):
        return default

    raw_value = parts[index].strip()

    if not raw_value:
        return default

    return _parse_non_negative_int(raw_value, field_name)


def _build_ssl_context(
    verify_ssl: bool,
) -> ssl.SSLContext:
    if not verify_ssl:
        return ssl._create_unverified_context()

    try:
        import certifi

    except ImportError:
        return ssl.create_default_context()

    return ssl.create_default_context(
        cafile=certifi.where()
    )


def _validate_balls(
    row: DaletouHistoryRow,
    prefix: str,
) -> None:
    fronts = [
        row.front1,
        row.front2,
        row.front3,
        row.front4,
        row.front5,
    ]

    backs = [
        row.back1,
        row.back2,
    ]

    invalid_fronts = [
        number
        for number in fronts
        if number < 1 or number > 35
    ]

    if invalid_fronts:
        raise DataFormatError(
            f"{prefix}front ball out of range 1-35: "
            f"{invalid_fronts}"
        )

    invalid_backs = [
        number
        for number in backs
        if number < 1 or number > 12
    ]

    if invalid_backs:
        raise DataFormatError(
            f"{prefix}back ball out of range 1-12: "
            f"{invalid_backs}"
        )

    if len(set(fronts)) != 5:
        raise DataFormatError(
            f"{prefix}front balls must be unique: "
            f"{fronts}"
        )

    if len(set(backs)) != 2:
        raise DataFormatError(
            f"{prefix}back balls must be unique: "
            f"{backs}"
        )


def _validate_table_name(table_name: str) -> None:
    if not re.match(r"^[a-zA-Z0-9_]+$", table_name):
        raise ValueError(
            f"invalid table name: {table_name}"
        )


def _fetch_existing_issue_numbers(
    table_name: str,
    issue_numbers: Iterable[int],
) -> set:
    existing_issue_numbers = set()

    issue_numbers = list(issue_numbers)

    quoted_table_name = connection.ops.quote_name(table_name)

    with connection.cursor() as cursor:
        for chunk in _chunks(issue_numbers, 1000):
            placeholders = ", ".join(
                ["%s"] * len(chunk)
            )

            cursor.execute(
                f"""
                SELECT issue_no
                FROM {quoted_table_name}
                WHERE issue_no IN ({placeholders})
                """,
                chunk,
            )

            existing_issue_numbers.update(
                row[0]
                for row in cursor.fetchall()
            )

    return existing_issue_numbers


def _build_upsert_sql(
    quoted_table_name: str,
) -> str:
    column_sql = ", ".join(DB_COLUMNS)

    placeholders = ", ".join(
        ["%s"] * len(DB_COLUMNS)
    )

    update_columns = [
        column
        for column in DB_COLUMNS
        if column != "issue_no"
    ]

    update_sql = ", ".join(
        f"{column}=new.{column}"
        for column in update_columns
    )

    return (
        f"INSERT INTO {quoted_table_name} "
        f"({column_sql}) "
        f"VALUES ({placeholders}) "
        f"AS new "
        f"ON DUPLICATE KEY UPDATE "
        f"{update_sql}"
    )


def _chunks(
    values: Sequence[int],
    size: int,
) -> Iterable[Sequence[int]]:
    for index in range(0, len(values), size):
        yield values[index:index + size]

