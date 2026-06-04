from django import forms
from dashboard.models import ServerRepairRecord


class ServerRepairForm(forms.ModelForm):

    class Meta:
        model = ServerRepairRecord
        fields = "__all__"
        exclude = [
            'server_sn',
            "server_vendor",
        ]
        widgets = {
            "report_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "repair_finish_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "return_factory_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "return_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
