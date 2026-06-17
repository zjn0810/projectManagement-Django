import csv
from pathlib import Path
import re
from django.db import transaction
from projectManage.models import Project, RepairRecord, ServerAsset
from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass(frozen=True)
class ImportResult:
    created: int = 0
    updated: int = 0
    unchanged: int = 0
    skipped: int = 0

    # 结构化 diff
    diffs: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class FieldDiff:
    field: str
    old: str
    new: str
    old_html: str = ""
    new_html: str = ""


@dataclass
class DryRunResult:
    created: int
    updated: int
    unchanged: int
    skipped: int
    diffs: list[str]


def get_project_stats(project: Project) -> dict:
    servers = ServerAsset.objects.filter(project=project, is_deleted=False)
    repairs = RepairRecord.objects.filter(server__project=project, is_deleted=False)

    return {
        "total_count": servers.count(),
        "normal_count": servers.filter(status=ServerAsset.STATUS_NORMAL).count(),
        "pending_count": repairs.filter(is_completed=RepairRecord.RepairStatus.PENDING).count(),
        "repairing_count": repairs.filter(is_completed=RepairRecord.RepairStatus.DOING).count(),
        "completed_count": repairs.filter(is_completed=RepairRecord.RepairStatus.DONE).count(),
    }


def get_sn_values(project: Project, stat_type: str) -> list[str]:
    servers = ServerAsset.objects.filter(project=project, is_deleted=False)
    repairs = RepairRecord.objects.filter(server__project=project, is_deleted=False)

    if stat_type == "all":
        return list(servers.order_by("sn").values_list("sn", flat=True))
    if stat_type == "normal":
        return list(
            servers.filter(status=ServerAsset.STATUS_NORMAL)
            .order_by("sn")
            .values_list("sn", flat=True)
        )
    if stat_type == "abnormal":
        return list(
            servers.filter(status=ServerAsset.STATUS_ABNORMAL)
            .order_by("sn")
            .values_list("sn", flat=True)
        )
    if stat_type == "repairing":
        return list(
            repairs.filter(is_completed=False)
            .order_by("server__sn")
            .values_list("server__sn", flat=True)
            .distinct()
        )
    if stat_type == "completed":
        return list(
            repairs.filter(is_completed=True)
            .order_by("server__sn")
            .values_list("server__sn", flat=True)
            .distinct()
        )
    return []


UNFINISHED_STATUSES = [
    RepairRecord.RepairStatus.PENDING,
    RepairRecord.RepairStatus.DOING,
]


def sync_server_status(server: ServerAsset) -> None:
    has_unfinished_repair = server.repair_records.filter(
        is_deleted=False,
        is_completed__in=UNFINISHED_STATUSES,
    ).exists()

    server.status = (
        ServerAsset.STATUS_ABNORMAL
        if has_unfinished_repair
        else ServerAsset.STATUS_NORMAL
    )

    server.save(update_fields=["status", "updated_at"])


def import_servers_from_table(project: Project, file_obj) -> ImportResult:
    rows = _read_table_rows(file_obj)
    required_columns = {"服务器SN", "供应商"}

    columns = set(rows[0].keys()) if rows else set()
    if not required_columns.issubset(columns):
        missing = required_columns - columns
        raise ValueError(f"文件缺少必要列：{', '.join(sorted(missing))}")

    created = 0
    updated = 0
    skipped = 0

    with transaction.atomic():
        for row in rows:
            sn = (row.get("服务器SN") or "").strip()
            supplier = (row.get("供应商") or "").strip()

            if not sn:
                skipped += 1
                continue

            _, was_created = ServerAsset.objects.update_or_create(
                project=project,
                sn=sn,
                defaults={
                    "supplier": supplier,
                    "is_deleted": False,
                },
            )

            if was_created:
                created += 1
            else:
                updated += 1

    return ImportResult(created=created, updated=updated, skipped=skipped)


def import_servers_from_csv(project: Project, file_obj) -> ImportResult:
    return import_servers_from_table(project, file_obj)


# 更新后的字段映射，包含所有新增的数量字段
CONFIG_COLUMN_MAP = {
    "服务器SN": "sn",
    "SN": "sn",
    "供应商": "supplier",
    "设备状态": "status",
    "状态": "status",
    "BMC_IP": "bmc_ip",
    "机柜": "rack",
    "机位": "rack_position",
    "服务器型号": "server_model",
    "CPU型号": "cpu_model",
    "内存型号": "memory_model",
    "内存数量": "memory_count",  # 新增
    "内存SN": "memory_sns",
    "系统盘型号": "sys_disk_model",
    "系统盘数量": "sys_disk_count",  # 新增
    "系统盘SN": "sys_disk_sns",
    "数据盘型号": "data_disk_model",
    "数据盘数量": "data_disk_count",  # 新增
    "数据盘SN": "data_disk_sns",
    "GPU型号": "gpu_model",
    "GPU数量": "gpu_count",
    "GPU_SN": "gpu_sns",
    "业务网卡型号": "service_network_card_model",
    "业务网卡数量": "service_network_card_count",  # 新增
    "业务网卡SN": "service_network_card_sns",
    "存储网卡型号": "storage_network_card_model",
    "存储网卡数量": "storage_network_card_count",  # 新增
    "存储网卡SN": "storage_network_card_sns",
    "计算网卡型号": "compute_network_card_model",
    "计算网卡数量": "compute_network_card_count",  # 新增
    "计算网卡SN": "compute_network_card_sns",
    "备注": "remark",
}


# =========================
# 主导入（写库 + diff）
# =========================

def import_server_config(project: Project, file_obj) -> ImportResult:
    rows = _read_table_rows(file_obj)

    created = 0
    updated = 0
    unchanged = 0
    skipped = 0
    diff_logs = []

    with transaction.atomic():
        for row in rows:
            data = _normalize_config_row(row)
            sn = data.pop("sn", "")

            if not sn:
                skipped += 1
                continue

            supplier = data.pop("supplier", "")
            defaults = {k: v for k, v in data.items() if v not in ("", None)}

            if supplier:
                defaults["supplier"] = supplier

            defaults["is_deleted"] = False

            server, created_flag = ServerAsset.objects.get_or_create(
                project=project,
                sn=sn,
                defaults=defaults,
            )

            if created_flag:
                created += 1
                continue

            diffs = _build_diff(server, defaults)

            if diffs:
                for d in diffs:
                    setattr(server, d.field, d.new)

                server.save()
                updated += 1

                diff_logs.append(_render_diff(sn, diffs))
            else:
                unchanged += 1

    return ImportResult(
        created=created,
        updated=updated,
        unchanged=unchanged,
        skipped=skipped,
        diffs=diff_logs,
    )


def _normalize_config_row(row: dict) -> dict:
    """
    将 Excel/CSV 原始行数据转换为 Django 模型可写入的数据格式

    处理内容包括：
    1. 字段名映射（中文列名 → 模型字段名）
    2. 基础字符串清洗（strip）
    3. 状态字段标准化
    4. 数值字段类型转换
    """

    normalized = {}

    # 所有需要转换为整数的数量字段
    count_fields = {
        "gpu_count",
        "memory_count",
        "sys_disk_count",
        "data_disk_count",
        "service_network_card_count",
        "storage_network_card_count",
        "compute_network_card_count"
    }

    # CONFIG_COLUMN_MAP:
    # Excel列名 → 模型字段名
    # 例如：服务器SN → sn
    for source_key, model_key in CONFIG_COLUMN_MAP.items():

        # 从原始 row 中取值
        value = row.get(source_key)

        # 如果该列不存在，跳过
        if value is None:
            continue

        # 基础清洗：转字符串 + 去空格
        value = str(value).strip()

        # 状态字段标准化（中文/数字 → 系统枚举）
        if model_key == "status":
            value = _normalize_status(value)

        # 处理所有数量字段，转换为整数
        if model_key in count_fields:
            try:
                # 处理空值
                if value == "" or value.lower() in ("none", "null"):
                    value = None
                else:
                    # 先转float再转int，支持 '8.0' → 8
                    value = int(float(value))
            except (ValueError, TypeError):
                value = None

        # SN深度清洗
        if model_key.endswith("_sns") or model_key.endswith("_sn"):
            value = _normalize_sn(value)

        # 写入模型字段
        normalized[model_key] = value

    return normalized


def _normalize_status(value: str) -> str:
    if value in {"异常", "abnormal", "0"}:
        return ServerAsset.STATUS_ABNORMAL
    return ServerAsset.STATUS_NORMAL


# =========================
# Diff工具
# =========================

def _build_diff(server: ServerAsset, defaults: dict) -> list[FieldDiff]:
    diffs = []

    # 需要统一类型转换的数量字段列表
    count_fields = [
        "gpu_count",
        "memory_count",
        "sys_disk_count",
        "data_disk_count",
        "service_network_card_count",
        "storage_network_card_count",
        "compute_network_card_count"
    ]

    for k, new_value in defaults.items():
        old_value = getattr(server, k, None)

        # 处理数量字段，统一转换为整数或None进行比较
        if k in count_fields:
            old_value = int(old_value) if old_value is not None else None
            new_value = int(new_value) if new_value is not None else None

        if old_value != new_value:
            diffs.append(FieldDiff(
                field=k,
                old=str(old_value) if old_value is not None else "",
                new=str(new_value) if new_value is not None else "",
            ))

    return diffs


def _render_diff(sn: str, diffs: list[FieldDiff]) -> dict:
    return {
        "sn": sn,
        "fields": [
            {
                "field": d.field,
                "old": d.old,
                "new": d.new,
            }
            for d in diffs
        ]
    }


# =========================
# 冲突检测
# =========================

def check_import_conflicts(rows: list[dict]) -> dict:
    seen = set()
    duplicates = []
    empty_sn = []
    dirty_sn = []

    for idx, row in enumerate(rows):
        sn = (row.get("服务器SN") or "").strip()

        if not sn:
            empty_sn.append(idx)
            continue

        # 脏数据（可按需收紧规则）
        if re.search(r"[^\w\-: ]", sn):
            dirty_sn.append((idx, sn))

        if sn in seen:
            duplicates.append((idx, sn))
        else:
            seen.add(sn)

    return {
        "duplicate_sn": duplicates,
        "empty_sn": empty_sn,
        "dirty_sn": dirty_sn,
    }


# =========================
# Dry-run（预览）
# =========================

def preview_import_server_config(project: Project, file_obj) -> DryRunResult:
    rows = _read_table_rows(file_obj)

    created = 0
    updated = 0
    unchanged = 0
    skipped = 0
    diffs = []

    for row in rows:
        data = _normalize_config_row(row)
        sn = data.pop("sn", "")

        if not sn:
            skipped += 1
            continue

        supplier = data.pop("supplier", "")
        defaults = {k: v for k, v in data.items() if v not in ("", None)}

        if supplier:
            defaults["supplier"] = supplier

        try:
            server = ServerAsset.objects.get(project=project, sn=sn)
        except ServerAsset.DoesNotExist:
            created += 1
            continue

        diff_list = _build_diff(server, defaults)

        if diff_list:
            updated += 1
            diffs.append(_render_diff(sn, diff_list))
        else:
            unchanged += 1

    return DryRunResult(
        created=created,
        updated=updated,
        unchanged=unchanged,
        skipped=skipped,
        diffs=diffs,
    )


# =========================
# CSV / Excel 读取
# =========================

def _read_table_rows(file_obj) -> list[dict]:
    suffix = Path(file_obj.name).suffix.lower()

    if suffix == ".csv":
        decoded_lines = (line.decode("utf-8-sig") for line in file_obj)
        return list(csv.DictReader(decoded_lines))

    if suffix in {".xls", ".xlsx"}:
        import pandas as pd
        df = pd.read_excel(file_obj).fillna("")
        return df.to_dict("records")

    raise ValueError("仅支持 CSV、XLS、XLSX 文件")


# =========================
# SN 清洗
# =========================

def _normalize_sn(value: str) -> str:
    if value is None:
        return ""

    value = str(value)

    # 统一分隔符
    value = re.sub(r"[,\，;；\n\r\t]+", " ", value)

    # 合并空格
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def _render_diff_struct(sn: str, diffs: list[FieldDiff]) -> dict:
    return {
        "sn": sn,
        "changes": [
            {
                "field": d.field,
                "old": d.old,
                "new": d.new,
            }
            for d in diffs
        ]
    }
