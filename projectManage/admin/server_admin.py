from django.contrib import admin

from projectManage.models import ServerAsset


@admin.register(ServerAsset)
class ServerAssetAdmin(admin.ModelAdmin):
    list_display = ("project", "sn", "supplier", "status", "updated_at")
    list_filter = ("project", "status", "supplier")
    search_fields = ("sn", "supplier", "project__name")
