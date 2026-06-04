# -*- coding: utf-8 -*-
import re
import os
from django.http import JsonResponse

def is_numeric(value):
    """检查值是否为数字"""
    try:
        int(value)
        return True
    except ValueError:
        return False

def highlight_critical_ecc_lines(text):
    """
    高亮 ECC 相关错误信息：
    - 非 0 的数值变红
    - 'Yes' 关键字变红
    """
    def highlight_match(match):
        key, value = match.group(1), match.group(2)
        if is_numeric(value) and int(value) != 0:
            return f'<span style="color: red; font-weight: bold;">{match.group(0)}</span>'
        elif value == "Yes":
            return f'<span style="color: red; font-weight: bold;">{match.group(0)}</span>'
        return match.group(0)

    error_pattern = re.compile(r"(SRAM Correctable|SRAM Uncorrectable Parity|SRAM Uncorrectable SEC-DED|"
                               r"DRAM Correctable|DRAM Uncorrectable|SRAM L2|SRAM SM|SRAM Microcontroller|"
                               r"SRAM PCIE|SRAM Other|Correctable Error|Uncorrectable Error|Pending|"
                               r"Remapping Failure Occurred|High|Partial|Low|None)\s*[:：]\s*(\d+|Yes|No)")

    return error_pattern.sub(highlight_match, text)

def read_nvidia_smi_q_log(directory):
    """读取并解析 nvidia-smi-q.log"""
    file_path = os.path.join(directory, "nvidia-smi-q.log")
    if not os.path.exists(file_path):
        return {"error": "nvidia-smi-q.log not found in the specified directory"}

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    gpu_pattern = re.compile(r"(GPU \S{8}:\S{2}:\S{2}\.\d)")
    gpu_blocks = gpu_pattern.split(content)

    if len(gpu_blocks) < 2:
        return {"error": "No valid GPU sections found in the log file."}

    attached_gpus_index = content.find("Attached GPUs")
    pre_content = content[:attached_gpus_index + len("Attached GPUs")]
    post_content = content[attached_gpus_index + len("Attached GPUs"):]

    gpu_info = []
    for i in range(1, len(gpu_blocks), 2):
        gpu_label = gpu_blocks[i].strip()
        gpu_block = gpu_blocks[i + 1].strip() if i + 1 < len(gpu_blocks) else ""

        errors = {
            "SRAM Correctable": 0,
            "SRAM Uncorrectable Parity": 0,
            "SRAM Uncorrectable SEC-DED": 0,
            "DRAM Correctable": 0,
            "DRAM Uncorrectable": 0,
            "SRAM L2": 0,
            "SRAM SM": 0,
            "SRAM Microcontroller": 0,
            "SRAM PCIE": 0,
            "SRAM Other": 0,
            "Correctable Error": 0,
            "Uncorrectable Error": 0,
            "Pending": "No",
            "Remapping Failure Occurred": "No",
            "High": 0,
            "Partial": 0,
            "Low": 0,
            "None": 0
        }

        error_pattern = re.compile(r"(SRAM Correctable|SRAM Uncorrectable Parity|SRAM Uncorrectable SEC-DED|"
                                   r"DRAM Correctable|DRAM Uncorrectable|SRAM L2|SRAM SM|SRAM Microcontroller|"
                                   r"SRAM PCIE|SRAM Other|Correctable Error|Uncorrectable Error|Pending|"
                                   r"Remapping Failure Occurred|High|Partial|Low|None)\s*[:：]\s*(\d+|Yes|No)")
        for match in error_pattern.finditer(gpu_block):
            error_type = match.group(1).strip()
            error_value = match.group(2).strip()
            if error_type in errors:
                errors[error_type] = int(error_value) if is_numeric(error_value) else error_value

        error_found = any(errors[key] != 0 and errors[key] != "No" for key in errors)

        gpu_info.append({
            "label": gpu_label,
            "content": highlight_critical_ecc_lines(gpu_block),
            "errors": errors,
            "error_found": error_found
        })

    return {
        "pre_content": highlight_critical_ecc_lines(pre_content),
        "post_content": highlight_critical_ecc_lines(post_content),
        "gpu_info": gpu_info
    }

def nvidia_smi_q_log(request):
    directory = request.GET.get('directory', '/path/to/logs')
    result = read_nvidia_smi_q_log(directory)
    return JsonResponse(result, safe=False)
