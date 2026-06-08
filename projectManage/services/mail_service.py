from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now
from django.db.models import Count
from projectManage.models import RepairRecord
import logging

logger = logging.getLogger(__name__)

# ----------------------
# 未完成状态
# ----------------------
UNFINISHED_STATUSES = [
    RepairRecord.RepairStatus.PENDING,
    RepairRecord.RepairStatus.DOING,
]

# ----------------------
# 状态文字映射
# ----------------------
STATUS_DISPLAY = {
    RepairRecord.RepairStatus.PENDING: "待处理",
    RepairRecord.RepairStatus.DOING: "维修中",
    RepairRecord.RepairStatus.DONE: "已完成",
}


# =========================
# 通用邮件发送
# =========================
def _send(subject, message):
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        settings.REPAIR_NOTIFY_EMAILS,
        fail_silently=False
    )


# =========================
# 统计函数（核心新增）
# =========================
def _get_status_summary(records):
    """
    返回：
    - 待处理数量
    - 维修中数量
    """
    return {
        "pending": records.filter(is_completed=RepairRecord.RepairStatus.PENDING).count(),
        "doing": records.filter(is_completed=RepairRecord.RepairStatus.DOING).count(),
    }


# =========================
# 1. 新维修通知
# =========================
def send_new_repair_email(record):
    try:
        subject = f"[新维修] {record.server.sn}"

        status_text = STATUS_DISPLAY.get(record.is_completed, record.is_completed)

        message = f"""
服务器：{record.server.sn}
故障描述：{record.fault_description or '-'}
故障原因：{record.fault_reason or '-'}
维修方式：{record.repair_method or '-'}
报修时间：{record.report_time}
当前状态：{status_text}
"""

        _send(subject, message)

    except Exception as e:
        logger.exception("new repair email failed: %s", e)


# =========================
# 2. 每日未完成维修
# =========================
def send_daily_unfinished_report():
    try:
        records = RepairRecord.objects.filter(
            is_deleted=False,
            is_completed__in=UNFINISHED_STATUSES
        ).select_related("server")

        records_list = list(records)

        lines = ["【故障设备清单】\n"]

        if not records_list:
            lines.append("当前无未完成维修记录")
            summary = {"pending": 0, "doing": 0}
        else:
            # 表头
            lines.append(f"{'服务器SN':<15} | {'状态'} | {'故障描述'}")
            lines.append("-" * 60)

            for r in records_list:
                status_text = STATUS_DISPLAY.get(r.is_completed, r.is_completed)
                lines.append(
                    f"{r.server.sn:<15} | {status_text} | {r.fault_description or '-'}"
                )

            summary = _get_status_summary(records)

        # ===== 统计区（新增）=====
        lines.append("\n======================")
        lines.append(f"待处理数量：{summary['pending']}")
        lines.append(f"维修中数量：{summary['doing']}")

        _send(
            subject="【日报】故障设备清单",
            message="\n".join(lines)
        )

    except Exception as e:
        logger.exception("daily report failed: %s", e)


# =========================
# 3. 每月维修报告
# =========================
def send_monthly_report():
    try:
        today = now()
        start = today.replace(day=1)

        records = RepairRecord.objects.filter(
            created_at__gte=start,
            is_deleted=False
        ).select_related("server")

        records_list = list(records)

        lines = ["【月度维修报告】\n"]

        if not records_list:
            lines.append("本月无维修记录")
            summary = {"pending": 0, "doing": 0}
        else:
            # 表头
            lines.append(f"{'服务器SN':<15} | {'状态'} | {'故障描述'}")
            lines.append("-" * 60)

            for r in records_list:
                status_text = STATUS_DISPLAY.get(r.is_completed, r.is_completed)
                lines.append(
                    f"{r.server.sn:<15} | {status_text} | {r.fault_description or '-'}"
                )

            summary = _get_status_summary(records)

        # ===== 统计区（新增）=====
        lines.append("\n======================")
        lines.append(f"待处理数量：{summary['pending']}")
        lines.append(f"维修中数量：{summary['doing']}")

        _send(
            subject="【月报】维修统计",
            message="\n".join(lines)
        )

    except Exception as e:
        logger.exception("monthly report failed: %s", e)
