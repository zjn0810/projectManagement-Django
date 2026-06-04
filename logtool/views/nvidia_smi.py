# -*- coding: utf-8 -*-
from django.http import JsonResponse
import os


# 读取 nvidia-smi.log 文件内容
def read_nvidia_smi_log(directory):
    file_path = os.path.join(directory, "nvidia-smi.log")
    if not os.path.exists(file_path):
        return {"error": "nvidia-smi.log not found in the specified directory"}

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    return {"log_content": content}


# nvidia-smi 视图，读取日志文件内容
def nvidia_smi_view(request):
    directory = request.GET.get('directory', '/path/to/logs')  # 默认路径
    result = read_nvidia_smi_log(directory)
    return JsonResponse(result)