from dashboard.models import suanlixiaozhen_device_sn_supplier_status
from django.shortcuts import render
def import_config(request):
    return render(request, 'serverManage/import_config.html')

