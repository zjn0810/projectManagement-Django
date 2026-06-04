from django.db import models


class Project(models.Model):

    PROJECT_STATUS = [
        ("planning", "规划中"),
        ("running", "进行中"),
        ("finished", "已结束"),
        ("stopped", "暂停"),
    ]

    # ===== 核心字段（建议必填）=====
    name = models.CharField(max_length=128, verbose_name="项目名称")

    # ===== 可选字段（关键修改点）=====
    gpu_model = models.CharField(max_length=128, verbose_name="GPU型号", null=True, blank=True)

    server_model = models.CharField(max_length=128, verbose_name="服务器型号", null=True, blank=True)

    location = models.CharField(max_length=256, verbose_name="项目地点", null=True, blank=True)

    entry_time = models.DateField(verbose_name="项目入场时间", null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=PROJECT_STATUS,
        default="planning",
        null=True,
        blank=True,
        verbose_name="项目状态"
    )

    customer_contact = models.CharField(max_length=64, verbose_name="客户对接人", null=True, blank=True)

    project_size = models.IntegerField(
        verbose_name="项目规模",
        null=True,
        blank=True
    )

    owner = models.CharField(max_length=64, verbose_name="我司负责人", null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name



class suanlixiaozhen_device_sn_supplier_status(models.Model):
    sn = models.CharField(max_length=128, unique=True)
    supplier = models.CharField(max_length=128)
    status = models.IntegerField(default=1)

    class Meta:
        db_table = "suanlixiaozhen_device_sn_supplier_status"




class ServerRepairRecord(models.Model):
    server_sn = models.CharField(max_length=64, verbose_name="服务器SN")
    server_vendor = models.CharField(max_length=64, verbose_name="服务器供应商")

    report_time = models.DateTimeField(verbose_name="报修时间")
    fault_description = models.TextField(null=True, blank=True, verbose_name="故障现象")

    is_completed = models.BooleanField(default=False, verbose_name="是否完成")
    repair_finish_time = models.DateTimeField(null=True, blank=True, verbose_name="维修完成时间")

    fault_reason = models.TextField(null=True, blank=True, verbose_name="故障原因")

    is_return_factory = models.BooleanField(default=False, verbose_name="是否返厂")
    return_factory_time = models.DateTimeField(null=True, blank=True, verbose_name="返厂时间")
    return_time = models.DateTimeField(null=True, blank=True, verbose_name="返回时间")

    return_status = models.BooleanField(default=False, verbose_name="返厂状态")

    repair_method = models.TextField(null=True, blank=True, verbose_name="维修方法")

    repair_entity = models.CharField(max_length=128, null=True, blank=True)

    remark = models.TextField(null=True, blank=True)

    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)
    fault_screenshot = models.CharField(
        max_length=500,
        null=True,
        blank=True,
        verbose_name="故障截图"
    )

    fault_log_path = models.CharField(
        max_length=500,
        null=True,
        blank=True,
        verbose_name="故障日志"
    )
    class Meta:
        db_table = "server_repair_record"
