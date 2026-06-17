# -*- coding: utf-8 -*-
# logtool/urls.py
from django.urls import path
from .views import index,nvidia_smi,D3c,lspci_vt,dmesg_NVRM,nvidia_bug_report,ecc_info,fabricmanager,document,lsmod,topo,\
    lspci_vvv, TempLimitCheck, config_json

urlpatterns = [
    path('index', index.index, name='index'),  # 正确绑定视图到 '/index'
    path('', index.index, name='index'),
    path('nvidia-smi/', nvidia_smi.nvidia_smi_view, name='nvidia_smi'),
    path('lspci-3d-c/', D3c.lspci_3d_c, name='lspci_3d_c'),
    path('lspci_vt/', lspci_vt.lspci_vt_log, name='lspci_vt'),
    path('dmesg-NVRM/', dmesg_NVRM.dmesg_nvrm_view, name='dmesg-nvrm'),
    path('nvidia-bug-report/',nvidia_bug_report.nvidia_bug_report_view, name='nvidia_bug_report'),
    path('nvidia-smi-q-log/',ecc_info.nvidia_smi_q_log, name='nvidia-smi-q-log'),
    path('fabricmanager/', fabricmanager.fetch_fabric_manager_logs, name='fabricmanager'),
    path('document/', document.document, name='documentManager'),
    path('lsmod/', lsmod.analyze_lsmod, name='lsmod'),
    path('topo/', topo.topo, name='topo'),
    path('lspci-vvv-log/', lspci_vvv.lspci_vvv_log, name='lspci-vvv-log'),
    path('check_gpu_temp/', TempLimitCheck.check_nvidia_smi_q_log, name='check_gpu_temp'),
    path('config_json/', config_json.parse_hardware_json, name='config_json'),
]
