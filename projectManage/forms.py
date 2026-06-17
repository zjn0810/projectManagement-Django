# projectManage/forms.py

from django import forms
from projectManage.models import Project, RepairRecord, ServerAsset
from django.forms.widgets import ClearableFileInput


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            "name",
            "gpu_model",
            "server_model",
            "location",
            "entry_time",
            "finish_time",
            "status",
            "customer_contact",
            "project_size",
            "owner",
            "notify_emails",    # 只保留这个
        ]
        widgets = {
            "entry_time": forms.DateInput(attrs={"type": "date"}),
            "finish_time": forms.DateInput(attrs={"type": "date"}),
            "notify_emails": forms.TextInput(attrs={
                "placeholder": "多个邮箱用英文逗号分隔，例如：a@example.com,b@example.com",
                "class": "form-control"
            }),
        }
        help_texts = {
            "notify_emails": "多个邮箱请用英文逗号分隔，将接收项目相关的通知邮件",
        }


class ServerAssetForm(forms.ModelForm):
    class Meta:
        model = ServerAsset
        fields = [
            "sn",
            "supplier",
            "status",
            "bmc_ip",
            "rack",
            "rack_position",
            "gpu_count",
            "gpu_model",
            "gpu_sns",
            "server_model",
            "cpu_model",
            "memory_model",
            "memory_sns",
            "memory_count",  # 新增
            "sys_disk_model",
            "sys_disk_sns",
            "sys_disk_count",  # 新增
            "data_disk_model",
            "data_disk_sns",
            "data_disk_count",  # 新增
            "service_network_card_model",
            "service_network_card_sns",
            "service_network_card_count",  # 新增
            "storage_network_card_model",
            "storage_network_card_sns",
            "storage_network_card_count",  # 新增
            "compute_network_card_model",
            "compute_network_card_sns",
            "compute_network_card_count",  # 新增
            "remark",
        ]


# 自定义一个简单的文件输入框，去除 "Change" 和 "Clear" 的文字显示
class CustomFileInput(ClearableFileInput):
    template_name = 'froms/widgets/custom_clearable_file_input.html'

    def __init__(self, attrs=None):
        if attrs is None: attrs = {}
        super().__init__(attrs)
        self.clear_checkbox_label = ''


class RepairRecordForm(forms.ModelForm):
    class Meta:
        model = RepairRecord
        fields = [
            "report_time", "fault_description", "is_completed",
            "repair_finish_time", "fault_reason", "is_return_factory",
            "return_factory_time", "return_time", "return_status",
            "repair_method", "repair_entity", "remark",
            "fault_screenshot", "fault_log_file",
        ]
        widgets = {
            "report_time": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "repair_finish_time": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "return_factory_time": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "return_time": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "fault_screenshot": CustomFileInput(attrs={"class": "form-control"}),
            "fault_log_file": CustomFileInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 确保文件字段不强制校验，防止清除后被拦截
        self.fields['fault_screenshot'].required = False
        self.fields['fault_log_file'].required = False
