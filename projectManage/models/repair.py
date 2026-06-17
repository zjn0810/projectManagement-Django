from django.db import models

from .base import BaseModel
from .server import ServerAsset


class RepairRecord(BaseModel):
    class RepairStatus(models.TextChoices):
        PENDING = "pending", "待处理"
        DOING = "doing", "维修中"
        DONE = "done", "已完成"

    class ReturnFactoryStatus(models.TextChoices):
        YES = "yes", "需返厂"
        NO = "no", "不返厂"
        UNKNOWN = "unknown", "待定"

    server = models.ForeignKey(
        ServerAsset,
        on_delete=models.CASCADE,
        related_name="repair_records",
        verbose_name="服务器",
    )
    report_time = models.DateTimeField(verbose_name="报修时间")
    fault_description = models.TextField(null=True, blank=True, verbose_name="故障现象")
    is_completed = models.CharField(
        max_length=20,
        choices=RepairStatus.choices,
        default=RepairStatus.PENDING,
        verbose_name="维修状态",
    )
    repair_finish_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="维修完成时间",
    )
    fault_reason = models.TextField(null=True, blank=True, verbose_name="故障原因")
    is_return_factory = models.CharField(
        max_length=20,
        choices=ReturnFactoryStatus.choices,
        default=ReturnFactoryStatus.UNKNOWN,
        verbose_name="是否需返厂",
    )
    return_factory_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="返厂时间",
    )
    return_time = models.DateTimeField(null=True, blank=True, verbose_name="返回机房时间")
    return_status = models.BooleanField(default=False, verbose_name="返厂状态")
    repair_method = models.TextField(null=True, blank=True, verbose_name="维修方法")
    repair_entity = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="维修主体",
    )
    remark = models.TextField(null=True, blank=True, verbose_name="备注")
    fault_screenshot = models.FileField(
        upload_to="repair_screenshot/",
        null=True,
        blank=True,
        verbose_name="故障截图(多图自行拼接)",
    )
    fault_log_file = models.FileField(
        upload_to="repair_log/",
        null=True,
        blank=True,
        verbose_name="故障日志",
    )

    class Meta:
        indexes = [
            models.Index(fields=["server", "is_completed"], name="pm_repair_server_done_idx"),
            models.Index(fields=["report_time"], name="pm_repair_report_time_idx"),
        ]
        verbose_name = "维修记录"
        verbose_name_plural = "维修记录"

    def __str__(self):
        return f"{self.server.sn} - {self.report_time:%Y-%m-%d}"
