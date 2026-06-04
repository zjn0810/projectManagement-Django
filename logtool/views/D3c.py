# -*- coding: utf-8 -*-
import re
from django.http import JsonResponse
import os


def lspci_3d_c(request):
    # 获取路径参数
    directory = request.GET.get('directory', '')

    # 检查路径是否有效
    if not directory or not os.path.exists(directory):
        return JsonResponse({'error': 'Invalid directory path or directory does not exist.'})

    # 拼接日志文件路径
    log_file_path = os.path.join(directory, 'lspci_vvv.log')

    # 检查日志文件是否存在
    if not os.path.exists(log_file_path):
        return JsonResponse({'error': f'File not found: {log_file_path}'})

    # 读取文件内容
    try:
        with open(log_file_path, 'r', encoding='utf-8', errors='ignore') as file:
            log_content = file.readlines()

        devices = []
        alert = ""  # 初始化为空字符串
        rev_warning = []

        # 使用正则表达式检查rev状态
        rev_pattern = re.compile(r"rev\s+ff")  # 匹配 "rev ff"

        # 假设每行包含类似的设备信息，查找包含 "3D controller" 的行
        for line in log_content:
            if "3D controller" in line:
                devices.append(line.strip())

                # 检查rev状态
                if rev_pattern.search(line):  # 使用正则表达式匹配
                    rev_warning.append(f"error: Device with 'rev ff' found - {line.strip()}")

        # 判断设备数量是否正常，若不正常显示警告
        expected_device_count = 8
        actual_device_count = len(devices)

        # 如果设备数量不符合预期，生成警告
        if actual_device_count != expected_device_count:
            alert += f"Warning: Expected {expected_device_count} devices, but found {actual_device_count}.\n"

        # 如果有rev状态警告，合并到alert中
        if rev_warning:
            alert += "\n" + "\n".join(rev_warning)

        # 返回设备信息和警告
        return JsonResponse({'devices': devices, 'alert': alert})

    except Exception as e:
        return JsonResponse({'error': str(e)})