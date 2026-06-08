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

    for field, value in cleaned_data.items():
        setattr(record, field, value)

    record.updated_by = user
    record.save()

    try:
        sync_server_status(record.server)
    except Exception as e:
        logger.exception("sync_server_status failed: %s", e)

    return record


# =========================
# 软删除（权限保留）
# =========================
def soft_delete_repair_record(record: RepairRecord, user) -> None:

    if not (user.is_superuser or record.created_by_id == user.id):
        raise PermissionDenied("无权限删除该维修记录")

    record.is_deleted = True
    record.updated_by = user

    record.save(update_fields=["is_deleted", "updated_by", "updated_at"])

    try:
        sync_server_status(record.server)
    except Exception as e:
        logger.exception("sync_server_status failed: %s", e)
