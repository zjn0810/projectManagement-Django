# -*- coding: utf-8 -*-
from django.http import JsonResponse
import os

def lspci_vvv_log(request):
    directory = request.GET.get('directory', '')
    log_file_path = os.path.join(directory, 'lspci_vvv.log')
    #print(f"Log file path: {log_file_path}")  # 调试输出
    if not os.path.exists(log_file_path):
        return JsonResponse({'error': 'Log file not found'}, status=404)

    try:
        # 读取日志文件
        with open(log_file_path, 'r', encoding='utf-8', errors='ignore') as log_file:
            log_content = log_file.readlines()

        total_lines = len(log_content)
        results = []
        temp_device = {}
        capturing = False
        field_map = {
            "Subsystem": "",
            "Physical Slot": "",
            "LnkCap": "",
            "LnkCtl": "",
            "LnkSta": "",
            "DevCap2": "",
            "DevCtl2": "",
            "LnkCap2": "",
            "LnkCtl2": ""
        }

        # 遍历日志内容
        for i, line in enumerate(log_content):
            line = line.strip()

            # 如果找到 3D controller 行
            if "3D controller" in line:
                capturing = True
                temp_device = {
                    "index": i,
                    "title": line,
                    "details": field_map.copy()
                }

            # 如果正在捕获相关设备信息
            if capturing:
                # 检查是否匹配到字段
                if line.startswith("Subsystem:"):
                    temp_device["details"]["Subsystem"] = line.split(":", 1)[1].strip()
                elif line.startswith("Physical Slot:"):
                    temp_device["details"]["Physical Slot"] = line.split(":", 1)[1].strip()
                elif line.startswith("LnkCap:"):
                    if temp_device["details"]["LnkCap"]:
                        temp_device["details"]["LnkCap"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["LnkCap"] = line.split(":", 1)[1].strip()
                elif line.startswith("LnkCtl:"):
                    if temp_device["details"]["LnkCtl"]:
                        temp_device["details"]["LnkCtl"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["LnkCtl"] = line.split(":", 1)[1].strip()
                elif line.startswith("LnkSta:"):
                    if temp_device["details"]["LnkSta"]:
                        temp_device["details"]["LnkSta"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["LnkSta"] = line.split(":", 1)[1].strip()
                elif line.startswith("DevCap2:"):
                    if temp_device["details"]["DevCap2"]:
                        temp_device["details"]["DevCap2"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["DevCap2"] = line.split(":", 1)[1].strip()
                elif line.startswith("DevCtl2:"):
                    if temp_device["details"]["DevCtl2"]:
                        temp_device["details"]["DevCtl2"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["DevCtl2"] = line.split(":", 1)[1].strip()
                elif line.startswith("LnkCap2:"):
                    if temp_device["details"]["LnkCap2"]:
                        temp_device["details"]["LnkCap2"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["LnkCap2"] = line.split(":", 1)[1].strip()
                elif line.startswith("LnkCtl2:"):
                    if temp_device["details"]["LnkCtl2"]:
                        temp_device["details"]["LnkCtl2"] += " " + line.split(":", 1)[1].strip()
                    else:
                        temp_device["details"]["LnkCtl2"] = line.split(":", 1)[1].strip()

                # 如果遇到空行或者最后一行，结束当前设备的捕获
                if line == "" or i == total_lines - 1:
                    results.append(temp_device)
                    capturing = False

        # 如果没有找到任何设备信息
        if not results:
            return JsonResponse({'error': 'No 3D controller found'}, status=404)

        # 将标签加上红色样式
        for device in results:
            for key, value in device["details"].items():
                if key in field_map:
                    # 添加HTML样式，将标签设为红色
                    device["details"][key] = f'<span style="color: red;">{key}:</span> {value}'

        return JsonResponse({'devices': results})

    except Exception as e:
        return JsonResponse({'error': f"Failed to read log file: {str(e)}"}, status=500)