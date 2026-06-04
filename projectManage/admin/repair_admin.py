from django.db import models

class BaseModel(models.Model):
    project = models.ForeignKey(
        "Project",
        null=True,
        blank=True,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(
        "auth.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_%(class)s"
    )

    updated_by = models.ForeignKey(
        "auth.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="updated_%(class)s"
    )

    is_deleted = models.BooleanField(default=False)

    class Meta:
        abstract = True
from django.contrib import admin

from projectManage.models import RepairRecord


@admin.register(RepairRecord)
class RepairRecordAdmin(admin.ModelAdmin):
    list_display = ("server", "report_time", "is_completed", "repair_entity", "updated_at")
    list_filter = ("server__project", "is_completed", "is_return_factory")
    search_fields = ("server__sn", "fault_description", "fault_reason")
