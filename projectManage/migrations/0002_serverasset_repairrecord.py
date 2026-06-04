# Generated for the reusable projectManage refactor.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("projectManage", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="ServerAsset",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(default=False)),
                ("sn", models.CharField(max_length=128, verbose_name="服务器SN")),
                ("supplier", models.CharField(blank=True, max_length=128, null=True, verbose_name="供应商")),
                ("status", models.CharField(choices=[("normal", "正常"), ("abnormal", "异常")], default="normal", max_length=20, verbose_name="设备状态")),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_%(class)s", to="auth.user")),
                ("project", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="servers", to="projectManage.project", verbose_name="所属项目")),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="updated_%(class)s", to="auth.user")),
            ],
            options={
                "verbose_name": "服务器资产",
                "verbose_name_plural": "服务器资产",
            },
        ),
        migrations.CreateModel(
            name="RepairRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(default=False)),
                ("report_time", models.DateTimeField(verbose_name="报修时间")),
                ("fault_description", models.TextField(blank=True, null=True, verbose_name="故障现象")),
                ("is_completed", models.BooleanField(default=False, verbose_name="是否完成")),
                ("repair_finish_time", models.DateTimeField(blank=True, null=True, verbose_name="维修完成时间")),
                ("fault_reason", models.TextField(blank=True, null=True, verbose_name="故障原因")),
                ("is_return_factory", models.BooleanField(default=False, verbose_name="是否返厂")),
                ("return_factory_time", models.DateTimeField(blank=True, null=True, verbose_name="返厂时间")),
                ("return_time", models.DateTimeField(blank=True, null=True, verbose_name="返回时间")),
                ("repair_method", models.TextField(blank=True, null=True, verbose_name="维修方法")),
                ("repair_entity", models.CharField(blank=True, max_length=128, null=True, verbose_name="维修主体")),
                ("remark", models.TextField(blank=True, null=True, verbose_name="备注")),
                ("fault_screenshot", models.FileField(blank=True, null=True, upload_to="repair_screenshot/", verbose_name="故障截图")),
                ("fault_log_file", models.FileField(blank=True, null=True, upload_to="repair_log/", verbose_name="故障日志")),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_%(class)s", to="auth.user")),
                ("server", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="repair_records", to="projectManage.serverasset", verbose_name="服务器")),
                ("updated_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="updated_%(class)s", to="auth.user")),
            ],
            options={
                "verbose_name": "维修记录",
                "verbose_name_plural": "维修记录",
            },
        ),
        migrations.AddConstraint(
            model_name="serverasset",
            constraint=models.UniqueConstraint(fields=("project", "sn"), name="unique_server_sn_per_project"),
        ),
        migrations.AddIndex(
            model_name="serverasset",
            index=models.Index(fields=["project", "status"], name="pm_server_project_status_idx"),
        ),
        migrations.AddIndex(
            model_name="serverasset",
            index=models.Index(fields=["sn"], name="pm_server_sn_idx"),
        ),
        migrations.AddIndex(
            model_name="repairrecord",
            index=models.Index(fields=["server", "is_completed"], name="pm_repair_server_done_idx"),
        ),
        migrations.AddIndex(
            model_name="repairrecord",
            index=models.Index(fields=["report_time"], name="pm_repair_report_time_idx"),
        ),
    ]
