# Generated for server configuration reuse fields.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("projectManage", "0002_serverasset_repairrecord"),
    ]

    operations = [
        migrations.AddField(
            model_name="repairrecord",
            name="return_status",
            field=models.BooleanField(default=False, verbose_name="返厂状态"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="bmc_ip",
            field=models.GenericIPAddressField(blank=True, null=True, verbose_name="BMC IP"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="cpu_model",
            field=models.CharField(blank=True, max_length=128, null=True, verbose_name="CPU型号"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="disk",
            field=models.CharField(blank=True, max_length=256, null=True, verbose_name="硬盘"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="gpu_count",
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name="GPU数量"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="gpu_model",
            field=models.CharField(blank=True, max_length=128, null=True, verbose_name="GPU型号"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="hostname",
            field=models.CharField(blank=True, max_length=128, null=True, verbose_name="主机名"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="management_ip",
            field=models.GenericIPAddressField(blank=True, null=True, verbose_name="管理IP"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="memory",
            field=models.CharField(blank=True, max_length=128, null=True, verbose_name="内存"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="nic_info",
            field=models.TextField(blank=True, null=True, verbose_name="网卡信息"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="os_version",
            field=models.CharField(blank=True, max_length=128, null=True, verbose_name="系统版本"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="rack",
            field=models.CharField(blank=True, max_length=64, null=True, verbose_name="机柜"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="rack_position",
            field=models.CharField(blank=True, max_length=64, null=True, verbose_name="机位"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="remark",
            field=models.TextField(blank=True, null=True, verbose_name="备注"),
        ),
        migrations.AddField(
            model_name="serverasset",
            name="server_model",
            field=models.CharField(blank=True, max_length=128, null=True, verbose_name="服务器型号"),
        ),
    ]
