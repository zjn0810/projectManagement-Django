# projectManage/admin.py

from django.contrib import admin
from projectManage.models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "project_size", "owner", "notify_emails", "updated_at")
    list_filter = ("status", "owner")
    search_fields = ("name", "gpu_model", "server_model", "location", "owner", "notify_emails")

    fieldsets = (
        ("基本信息", {
            "fields": ("name", "location", "status", "project_size")
        }),
        ("硬件配置", {
            "fields": ("gpu_model", "server_model")
        }),
        ("时间信息", {
            "fields": ("entry_time", "finish_time")
        }),
        ("联系人信息", {
            "fields": ("customer_contact", "owner", "notify_emails"),
            "description": "notify_emails: 通知邮箱，多个用逗号分隔"
        }),
    )

    readonly_fields = ("created_at", "updated_at")
