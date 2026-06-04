# -*- coding: utf-8 -*-
from django.http import JsonResponse
import os
import re

def check_nvidia_smi_q_log(request):
    directory = request.GET.get('directory', '')
    log_file_path = os.path.join(directory, 'nvidia-smi_a.log')

    if not os.path.exists(log_file_path):
        return JsonResponse({'error': 'nvidia-smi-q.log not found'}, status=404)

    try:
        with open(log_file_path, 'r', encoding='utf-8', errors='ignore') as log_file:
            log_content = log_file.readlines()

        total_lines = len(log_content)
        results = []
        gpu_index = -1
        bus_id = None
        current_temp = None
        tlimit_temp = None
        serial_number = None

        # 遍历日志内容
        for i, line in enumerate(log_content):
            line = line.strip()

            # 遇到新GPU
            if re.match(r'^GPU\s+[0-9A-Fa-f]{8}:', line):
                gpu_index += 1
                bus_id = None
                current_temp = None
                tlimit_temp = None
                serial_number = None  # 重置序列号

            # 读取 BusId
            if "Bus Id" in line:
                bus_id_parts = line.split(":")[1:]
                bus_id = ":".join([part.strip() for part in bus_id_parts])

            # 读取当前温度
            if "GPU Current Temp" in line:
                match = re.search(r'(\d+)\s*C', line)
                if match:
                    current_temp = int(match.group(1))

            # 读取T.Limit温度并校验
            if "GPU T.Limit Temp" in line:
                match = re.search(r'(\d+)\s*C', line)
                if match:
                    tlimit_temp = int(match.group(1))
                    if current_temp is not None and tlimit_temp is not None:
                        temp_sum = current_temp + tlimit_temp
                        if temp_sum != 87:
                            results.append({
                                "gpu_index": gpu_index,
                                "bus_id": bus_id if bus_id else "Unknown",
                                "current_temp": current_temp,
                                "tlimit_temp": tlimit_temp,
                                "sum": temp_sum,
                                "error": "阈值异常",
                                "serial_number": serial_number if serial_number else "Unknown"
                            })

            # 读取序列号（假设序列号包含 "Serial Number" 字样）
            if "Serial Number" in line:
                match = re.search(r'Serial Number\s*:\s*(\S+)', line)
                if match:
                    serial_number = match.group(1)

        # 最终返回
        if not results:
            return JsonResponse({'status': 'ok', 'message': 'All GPU temperatures normal.'})
        else:
            return JsonResponse({'status': 'error', 'errors': results})

    except Exception as e:
        return JsonResponse({'error': f"Failed to read log file: {str(e)}"}, status=500)