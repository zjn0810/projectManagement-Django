# projectManage/models.py

from django.db import models
from .base import BaseModel


class Project(BaseModel):

    PROJECT_STATUS = [
        ("planning", "规划中"),
        ("running", "进行中"),
        ("finished", "已结束"),
        ("stopped", "暂停"),
    ]

    name = models.CharField(
        max_length=128,
        verbose_name="项目名称"
    )

    gpu_model = models.CharField(
        max_length=128,
        verbose_name="GPU型号",
        null=True,
        blank=True
    )

    server_model = models.CharField(
        max_length=128,
        verbose_name="服务器型号",
        null=True,
        blank=True
    )

    location = models.CharField(
        max_length=256,
        verbose_name="项目地点",
        null=True,
        blank=True
    )

    entry_time = models.DateField(
        verbose_name="项目入场时间",
        null=True,
        blank=True
    )
    finish_time = models.DateField(
        verbose_name="项目交付结束时间",
        null=True,
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=PROJECT_STATUS,
        default="planning",
        verbose_name="项目状态"
    )

    customer_contact = models.CharField(
        max_length=64,
        verbose_name="客户对接人",
        null=True,
        blank=True
    )

    project_size = models.IntegerField(
        verbose_name="项目规模",
        null=True,
        blank=True
    )

    owner = models.CharField(
        max_length=64,
        verbose_name="我司负责人",
        null=True,
        blank=True
    )

    # ========== 通知邮箱字段 ==========
    notify_emails = models.CharField(
        max_length=512,
        verbose_name="通知邮箱",
        help_text="多个邮箱用逗号分隔，例如：zhangsan@example.com,lisi@example.com",
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name
