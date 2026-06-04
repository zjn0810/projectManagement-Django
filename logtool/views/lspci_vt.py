# -*- coding: utf-8 -*-
from django.http import JsonResponse
import os


# 读取 lspcivt.log 文件内容
def read_lspci_vt_log(directory):
    file_path = os.path.join(directory, "lspci_vt.log")
    if not os.path.exists(file_path):
        return {"error": "lspcivt.log not found in the specified directory"}

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    return {"log_content": content}


# nvidia-smi 视图，读取日志文件内容
def lspci_vt_log(request):
    directory = request.GET.get('directory', '/path/to/logs')  # 默认路径
    result = read_lspci_vt_log(directory)
    return JsonResponse(result)