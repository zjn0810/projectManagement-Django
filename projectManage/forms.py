from django import forms

from projectManage.models import Project, RepairRecord, ServerAsset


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
        ]
        widgets = {
            "entry_time": forms.DateInput(attrs={"type": "date"}),
            "finish_time": forms.DateInput(attrs={"type": "date"}),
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
            "server_model",
            "cpu_model",
            "memory_model",
            "memory_sns",
            "sys_disk_model",
            "sys_disk_sns",
            "data_disk_model",
            "data_disk_sns",
            "gpu_model",
            "gpu_sns",
            "service_network_card_model",
            "service_network_card_sns",
            "storage_network_card_model",
            "storage_network_card_sns",
            "compute_network_card_model",
            "compute_network_card_sns",
            "remark",
        ]


class RepairRecordForm(forms.ModelForm):
    class Meta:
        model = RepairRecord
        fields = [
            "report_time",
            "fault_description",
            "is_completed",
            "repair_finish_time",
            "fault_reason",
            "is_return_factory",
            "return_factory_time",
            "return_time",
            "return_status",
            "repair_method",
            "repair_entity",
            "remark",
            "fault_screenshot",
            "fault_log_file",
        ]
        widgets = {
            "report_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "repair_finish_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "return_factory_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "return_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
