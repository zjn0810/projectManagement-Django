from projectManage.models import RepairRecord, ServerAsset
from projectManage.services.server_service import sync_server_status


def create_repair_record(server: ServerAsset, cleaned_data: dict) -> RepairRecord:
    record = RepairRecord.objects.create(server=server, **cleaned_data)
    sync_server_status(server)
    return record


def update_repair_record(record: RepairRecord, cleaned_data: dict) -> RepairRecord:
    for field, value in cleaned_data.items():
        setattr(record, field, value)

    record.save()
    sync_server_status(record.server)
    return record


def soft_delete_repair_record(record: RepairRecord) -> None:
    server = record.server
    record.is_deleted = True
    record.save(update_fields=["is_deleted", "updated_at"])
    sync_server_status(server)
