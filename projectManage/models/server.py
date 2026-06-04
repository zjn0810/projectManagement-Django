from django.db import models

from .base import BaseModel
from .project import Project


class ServerAsset(BaseModel):
    STATUS_NORMAL = "normal"
    STATUS_ABNORMAL = "abnormal"

    STATUS_CHOICES = [
        (STATUS_NORMAL, "正常"),
        (STATUS_ABNORMAL, "异常"),
    ]

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="servers",
        verbose_name="所属项目",
    )
    sn = models.CharField(max_length=128, verbose_name="服务器SN")
    supplier = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="供应商",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NORMAL,
        verbose_name="设备状态",
    )

    bmc_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="BMC IP",
    )
    rack = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        verbose_name="机柜",
    )
    rack_position = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        verbose_name="机位",
    )
    server_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="服务器型号",
    )
    cpu_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="CPU型号",
    )
    memory_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="内存型号",
    )
    memory_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="内存SN列表（逗号分隔）",
    )
    sys_disk_model = models.CharField(
        max_length=256,
        null=True,
        blank=True,
        verbose_name="系统盘型号",
    )
    sys_disk_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="系统盘SN列表（逗号分隔）",
    )
    data_disk_model = models.CharField(
        max_length=256,
        null=True,
        blank=True,
        verbose_name="数据盘型号",
    )
    data_disk_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="数据盘SN列表（逗号分隔）",
    )
    gpu_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="GPU型号",
    )
    gpu_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="GPU SN列表（逗号分隔）",
    )
    gpu_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="GPU 数量"
    )
    service_network_card_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="业务网卡型号",
    )
    service_network_card_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="业务网卡SN列表（逗号分隔）",
    )
    storage_network_card_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="存储网卡型号",
    )
    storage_network_card_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="存储网卡SN列表（逗号分隔）",
    )
    compute_network_card_model = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        verbose_name="计算网卡型号",
    )
    compute_network_card_sns = models.TextField(
        null=True,
        blank=True,
        verbose_name="计算网卡SN列表（逗号分隔）",
    )
    remark = models.TextField(
        null=True,
        blank=True,
        verbose_name="备注",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "sn"],
                name="unique_server_sn_per_project",
            )
        ]
        indexes = [
            models.Index(fields=["project", "status"], name="pm_server_project_status_idx"),
            models.Index(fields=["sn"], name="pm_server_sn_idx"),
        ]
        verbose_name = "服务器资产"
        verbose_name_plural = "服务器资产"

    def __str__(self):
        return f"{self.project.name} - {self.sn}"
