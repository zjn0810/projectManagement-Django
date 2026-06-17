from django.core.exceptions import PermissionDenied
from projectManage.models import RepairRecord, ServerAsset
from projectManage.services.server_service import sync_server_status
import logging

logger = logging.getLogger(__name__)


# =========================
# 创建维修记录（关键修复：keyword-only）
# =========================
def create_repair_record(*, server: ServerAsset, cleaned_data: dict, user) -> RepairRecord:

    if not server:
        raise ValueError("server cannot be None")

    if not user:
        raise ValueError("user cannot be None")

    record = RepairRecord.objects.create(
        server=server,
        created_by=user,
        updated_by=user,
        **cleaned_data
    )

    try:
        sync_server_status(server)
    except Exception as e:
        logger.exception("sync_server_status failed: %s", e)

    try:
        from projectManage.services.mail_service import send_new_repair_email
        send_new_repair_email(record)
    except Exception as e:
        logger.exception("send_new_repair_email failed: %s", e)

    return record


# =========================
# 更新
# =========================
def update_repair_record(record: RepairRecord, cleaned_data: dict, user) -> RepairRecord:
    # 明确定义文件字段名
    file_fields = ['fault_screenshot', 'fault_log_file']

    for field, value in cleaned_data.items():
        if field in file_fields:
            # 1. 检测到清除请求 (前端传来 False)
            if value is False:
                old_file = getattr(record, field)
                if old_file:
                    old_file.delete(save=False)  # 物理删除
                setattr(record, field, None)

            # 2. 检测到新文件上传 (传来的是 File 对象)
            elif value is not None:
                # 如果之前有文件且与新文件不同，先删旧文件
                old_file = getattr(record, field)
                if old_file and old_file != value:
                    old_file.delete(save=False)
                setattr(record, field, value)

            # value 为 None 时什么都不做，保留原文件
            continue

        # 3. 其他非文件字段正常更新
        setattr(record, field, value)

    record.updated_by = user
    record.save()

    try:
        sync_server_status(record.server)
    except Exception as e:
        logger.exception("sync_server_status failed: %s", e)

    return record

# =========================
# 软删除（同时删除附件）
# =========================
def soft_delete_repair_record(record: RepairRecord, user) -> None:

    # 权限校验
    if not (user.is_superuser or record.created_by_id == user.id):
        raise PermissionDenied("无权限删除该维修记录")

    # 删除故障截图
    if record.fault_screenshot:
        try:
            record.fault_screenshot.delete(save=False)
        except Exception as e:
            logger.exception(
                "删除故障截图失败(record_id=%s): %s",
                record.id,
                e,
            )

    # 删除故障日志
    if record.fault_log_file:
        try:
            record.fault_log_file.delete(save=False)
        except Exception as e:
            logger.exception(
                "删除故障日志失败(record_id=%s): %s",
                record.id,
                e,
            )

    # 软删除记录
    record.is_deleted = True
    record.updated_by = user

    record.save(
        update_fields=[
            "is_deleted",
            "updated_by",
            "updated_at",
        ]
    )

    # 同步服务器状态
    try:
        sync_server_status(record.server)
    except Exception as e:
        logger.exception(
            "sync_server_status failed(record_id=%s): %s",
            record.id,
            e,
        )
