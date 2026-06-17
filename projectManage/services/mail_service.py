# projectManage/services/mail_service.py

from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now, localtime
from projectManage.models import RepairRecord, Project
import logging
from datetime import timedelta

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
def _send(subject, message, to_emails=None):
    """发送邮件，支持指定收件人"""
    recipients = to_emails or settings.REPAIR_NOTIFY_EMAILS

    if isinstance(recipients, str):
        recipients = [recipients]

    if not recipients:
        logger.warning("没有收件人，邮件发送跳过: %s", subject)
        return

    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        recipients,
        fail_silently=False
    )


# =========================
# 获取项目的收件人邮箱
# =========================
def _get_project_emails(project):
    """获取项目对应的通知邮箱列表"""
    if not project:
        return settings.REPAIR_NOTIFY_EMAILS

    recipients = []

    if hasattr(project, 'notify_emails') and project.notify_emails:
        emails = [email.strip() for email in project.notify_emails.split(',') if email.strip()]
        recipients.extend(emails)

    recipients = list(set(recipients))

    if not recipients:
        recipients = settings.REPAIR_NOTIFY_EMAILS
        if isinstance(recipients, str):
            recipients = [recipients]

    return recipients


# =========================
# 1. 新维修通知
# =========================
def send_new_repair_email(record):
    """新维修通知 - 发送给对应项目的负责人"""
    try:
        project = None
        if hasattr(record.server, 'project') and record.server.project:
            project = record.server.project

        if not project:
            logger.warning("维修记录 %s 没有关联项目，使用全局邮箱", record.id)
            project_name = "未知项目"
            to_emails = settings.REPAIR_NOTIFY_EMAILS
        else:
            project_name = project.name
            to_emails = _get_project_emails(project)

        subject = f"[{project_name}] 新维修通知 - {record.server.sn}"

        status_text = STATUS_DISPLAY.get(record.is_completed, record.is_completed)

        message = f"""
项目名称：{project_name}
服务器：{record.server.sn}
故障描述：{record.fault_description or '-'}
故障原因：{record.fault_reason or '-'}
维修方式：{record.repair_method or '-'}
报修时间：{record.report_time}
当前状态：{status_text}
"""

        _send(subject, message, to_emails)

    except Exception as e:
        logger.exception("new repair email failed: %s", e)


# =========================
# 2. 每日未完成维修报告
# =========================
def send_daily_unfinished_report():
    """每日报告 - 按项目分别发送"""
    try:
        projects = Project.objects.filter(is_deleted=False)

        if not projects:
            logger.warning("没有找到任何项目，跳过每日报告")
            return

        for project in projects:
            _send_daily_report_for_project(project)

    except Exception as e:
        logger.exception("daily report failed: %s", e)


def _send_daily_report_for_project(project):
    """为单个项目发送每日报告"""
    try:
        records = RepairRecord.objects.filter(
            is_deleted=False,
            is_completed__in=UNFINISHED_STATUSES,
            server__project=project
        ).select_related("server")

        records_list = list(records)
        to_emails = _get_project_emails(project)

        current_time = localtime(now())

        lines = [f"【{project.name} - 故障设备清单】"]
        lines.append(f"统计时间：{current_time.strftime('%Y-%m-%d %H:%M')}")
        lines.append("")

        if not records_list:
            lines.append("当前无未完成维修记录")
        else:
            pending_count = records.filter(is_completed=RepairRecord.RepairStatus.PENDING).count()
            doing_count = records.filter(is_completed=RepairRecord.RepairStatus.DOING).count()

            lines.append("======================")
            lines.append(f"待处理数量：{pending_count}")
            lines.append(f"维修中数量：{doing_count}")
            lines.append("======================\n")

            if pending_count > 0:
                lines.append("【待处理】")
                lines.append(f"{'服务器SN':<15} | {'报修时间':<16} | {'故障描述'}")
                lines.append("-" * 60)
                for r in records_list:
                    if r.is_completed == RepairRecord.RepairStatus.PENDING:
                        report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                        lines.append(
                            f"{r.server.sn:<15} | {report_time:<16} | {r.fault_description or '-'}"
                        )
                lines.append("")

            if doing_count > 0:
                lines.append("【维修中】")
                lines.append(f"{'服务器SN':<15} | {'报修时间':<16} | {'故障描述'}")
                lines.append("-" * 60)
                for r in records_list:
                    if r.is_completed == RepairRecord.RepairStatus.DOING:
                        report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                        lines.append(
                            f"{r.server.sn:<15} | {report_time:<16} | {r.fault_description or '-'}"
                        )
                lines.append("")

        _send(
            subject=f"【{project.name}日报】故障设备清单 - {current_time.strftime('%Y-%m-%d')}",
            message="\n".join(lines),
            to_emails=to_emails
        )

        logger.info("每日报告已发送给项目 %s 的收件人: %s", project.name, to_emails)

    except Exception as e:
        logger.exception("daily report for project %s failed: %s", project.name, e)


# =========================
# 3. 每月维修报告
# =========================
def send_monthly_report():
    """月度报告 - 按项目分别发送"""
    try:
        projects = Project.objects.filter(is_deleted=False)

        if not projects:
            logger.warning("没有找到任何项目，跳过月度报告")
            return

        for project in projects:
            _send_monthly_report_for_project(project)

    except Exception as e:
        logger.exception("monthly report failed: %s", e)


def _send_monthly_report_for_project(project):
    """为单个项目发送月度报告"""
    try:
        today = localtime(now())
        start_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        if start_of_month.month == 12:
            next_month = start_of_month.replace(year=start_of_month.year + 1, month=1)
        else:
            next_month = start_of_month.replace(month=start_of_month.month + 1)

        # 1. 本月新增的维修（按创建时间统计）
        new_records = RepairRecord.objects.filter(
            created_at__gte=start_of_month,
            created_at__lt=next_month,
            is_deleted=False,
            server__project=project
        ).select_related("server")

        # 2. 本月完成的维修（按 repair_finish_time 统计）
        completed_records = RepairRecord.objects.filter(
            is_deleted=False,
            server__project=project,
            is_completed=RepairRecord.RepairStatus.DONE,
            repair_finish_time__gte=start_of_month,
            repair_finish_time__lt=next_month
        ).select_related("server")

        # 3. 当前未完成的维修
        unfinished_records = RepairRecord.objects.filter(
            is_deleted=False,
            server__project=project,
            is_completed__in=UNFINISHED_STATUSES
        ).select_related("server")

        new_list = list(new_records)
        completed_list = list(completed_records)
        unfinished_list = list(unfinished_records)

        to_emails = _get_project_emails(project)

        lines = [f"【{project.name} - 月度维修报告】"]
        lines.append(f"统计周期：{start_of_month.strftime('%Y年%m月')}")
        lines.append(f"统计时间：{today.strftime('%Y-%m-%d %H:%M')}")
        lines.append("")

        new_count = len(new_list)
        completed_count = len(completed_list)
        pending_count = len([r for r in unfinished_list if r.is_completed == RepairRecord.RepairStatus.PENDING])
        doing_count = len([r for r in unfinished_list if r.is_completed == RepairRecord.RepairStatus.DOING])

        lines.append("======================")
        lines.append(f"本月新增维修：{new_count}")
        lines.append(f"本月完成维修：{completed_count}")
        lines.append(f"当前待处理：{pending_count}")
        lines.append(f"当前维修中：{doing_count}")

        if new_count > 0:
            completion_rate = (completed_count / new_count) * 100
            lines.append(f"本月完成率：{completion_rate:.1f}%")
        lines.append("======================\n")

        # 本月新增列表
        if new_count > 0:
            lines.append("【本月新增维修】")
            lines.append(f"{'服务器SN':<15} | {'报修时间':<16} | {'当前状态':<8} | {'故障描述'}")
            lines.append("-" * 70)
            for r in new_list[:20]:
                status_text = STATUS_DISPLAY.get(r.is_completed, r.is_completed)
                report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                lines.append(
                    f"{r.server.sn:<15} | {report_time:<16} | {status_text:<8} | {r.fault_description or '-'}"
                )
            if new_count > 20:
                lines.append(f"... 共 {new_count} 条记录，仅显示前20条")
            lines.append("")

        # 本月完成列表
        if completed_count > 0:
            lines.append("【本月完成维修】")
            lines.append(f"{'服务器SN':<15} | {'完成时间':<16} | {'报修时间':<16} | {'故障描述'}")
            lines.append("-" * 75)
            for r in completed_list[:20]:
                complete_time = r.repair_finish_time
                complete_time_str = complete_time.strftime('%m-%d %H:%M') if complete_time else '-'
                report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                lines.append(
                    f"{r.server.sn:<15} | {complete_time_str:<16} | {report_time:<16} | {r.fault_description or '-'}"
                )
            if completed_count > 20:
                lines.append(f"... 共 {completed_count} 条记录，仅显示前20条")
            lines.append("")

        # 未完成列表
        if pending_count > 0 or doing_count > 0:
            lines.append("【当前未完成维修】")
            lines.append(f"{'服务器SN':<15} | {'状态':<8} | {'报修时间':<16} | {'故障描述'}")
            lines.append("-" * 70)
            for r in unfinished_list[:20]:
                status_text = STATUS_DISPLAY.get(r.is_completed, r.is_completed)
                report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                lines.append(
                    f"{r.server.sn:<15} | {status_text:<8} | {report_time:<16} | {r.fault_description or '-'}"
                )
            if len(unfinished_list) > 20:
                lines.append(f"... 共 {len(unfinished_list)} 条记录，仅显示前20条")
            lines.append("")

        _send(
            subject=f"【{project.name}月报】维修统计 - {start_of_month.strftime('%Y年%m月')}",
            message="\n".join(lines),
            to_emails=to_emails
        )

        logger.info("月度报告已发送给项目 %s 的收件人: %s", project.name, to_emails)

    except Exception as e:
        logger.exception("monthly report for project %s failed: %s", project.name, e)


# =========================
# 4. 周报
# =========================
def send_weekly_report():
    """每周报告 - 按项目分别发送"""
    try:
        projects = Project.objects.filter(is_deleted=False)

        if not projects:
            logger.warning("没有找到任何项目，跳过周报")
            return

        for project in projects:
            _send_weekly_report_for_project(project)

    except Exception as e:
        logger.exception("weekly report failed: %s", e)


def _send_weekly_report_for_project(project):
    """为单个项目发送周报"""
    try:
        today = localtime(now())
        start_of_week = today - timedelta(days=today.weekday())
        start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_week = start_of_week + timedelta(days=7)

        # 本周新增（按创建时间）
        new_records = RepairRecord.objects.filter(
            created_at__gte=start_of_week,
            created_at__lt=end_of_week,
            is_deleted=False,
            server__project=project
        ).select_related("server")

        # 本周完成（按 repair_finish_time）
        completed_records = RepairRecord.objects.filter(
            is_deleted=False,
            server__project=project,
            is_completed=RepairRecord.RepairStatus.DONE,
            repair_finish_time__gte=start_of_week,
            repair_finish_time__lt=end_of_week
        ).select_related("server")

        # 当前未完成
        unfinished_records = RepairRecord.objects.filter(
            is_deleted=False,
            server__project=project,
            is_completed__in=UNFINISHED_STATUSES
        ).select_related("server")

        new_list = list(new_records)
        completed_list = list(completed_records)
        unfinished_list = list(unfinished_records)

        to_emails = _get_project_emails(project)

        lines = [f"【{project.name} - 周度维修报告】"]
        lines.append(f"统计周期：{start_of_week.strftime('%Y-%m-%d')} 至 {today.strftime('%Y-%m-%d')}")
        lines.append(f"统计时间：{today.strftime('%Y-%m-%d %H:%M')}")
        lines.append("")

        new_count = len(new_list)
        completed_count = len(completed_list)
        pending_count = len([r for r in unfinished_list if r.is_completed == RepairRecord.RepairStatus.PENDING])
        doing_count = len([r for r in unfinished_list if r.is_completed == RepairRecord.RepairStatus.DOING])

        lines.append("======================")
        lines.append(f"本周新增维修：{new_count}")
        lines.append(f"本周完成维修：{completed_count}")
        lines.append(f"当前待处理：{pending_count}")
        lines.append(f"当前维修中：{doing_count}")

        if new_count > 0:
            completion_rate = (completed_count / new_count) * 100
            lines.append(f"本周完成率：{completion_rate:.1f}%")
        lines.append("======================\n")

        # 本周新增列表
        if new_count > 0:
            lines.append("【本周新增维修】")
            lines.append(f"{'服务器SN':<15} | {'报修时间':<16} | {'状态':<8} | {'故障描述'}")
            lines.append("-" * 70)
            for r in new_list[:20]:
                status_text = STATUS_DISPLAY.get(r.is_completed, r.is_completed)
                report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                lines.append(
                    f"{r.server.sn:<15} | {report_time:<16} | {status_text:<8} | {r.fault_description or '-'}"
                )
            if new_count > 20:
                lines.append(f"... 共 {new_count} 条记录，仅显示前20条")
            lines.append("")

        # 未完成列表
        if pending_count > 0 or doing_count > 0:
            lines.append("【当前未完成维修】")
            lines.append(f"{'服务器SN':<15} | {'状态':<8} | {'报修时间':<16} | {'故障描述'}")
            lines.append("-" * 70)
            for r in unfinished_list[:20]:
                status_text = STATUS_DISPLAY.get(r.is_completed, r.is_completed)
                report_time = r.report_time.strftime('%m-%d %H:%M') if r.report_time else '-'
                lines.append(
                    f"{r.server.sn:<15} | {status_text:<8} | {report_time:<16} | {r.fault_description or '-'}"
                )
            if len(unfinished_list) > 20:
                lines.append(f"... 共 {len(unfinished_list)} 条记录，仅显示前20条")
            lines.append("")

        _send(
            subject=f"【{project.name}周报】维修统计 - {start_of_week.strftime('%m%d')}~{today.strftime('%m%d')}",
            message="\n".join(lines),
            to_emails=to_emails
        )

        logger.info("周报已发送给项目 %s 的收件人: %s", project.name, to_emails)

    except Exception as e:
        logger.exception("weekly report for project %s failed: %s", project.name, e)
