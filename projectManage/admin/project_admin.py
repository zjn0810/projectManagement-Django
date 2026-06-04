from django.contrib import admin

from projectManage.models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "project_size", "owner", "updated_at")
    list_filter = ("status", "owner")
    search_fields = ("name", "gpu_model", "server_model", "location", "owner")
