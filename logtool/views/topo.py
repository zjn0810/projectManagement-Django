# -*- coding: utf-8 -*-
import os
from django.http import JsonResponse

def topo(request):
    directory = request.GET.get('directory', '/path/to/logs')
    p2p_log_file = os.path.join(directory, 'nvidia-smi_topo_-p2p_r.log')
    matrix_log_file = os.path.join(directory, 'nvidia-smi_topo_matrix.log')

    if not os.path.exists(p2p_log_file) or not os.path.exists(matrix_log_file):
        return JsonResponse({"error": "One or both log files not found."})

    p2p_lines = []
    matrix_lines = []

    # 解析 p2p_r.log 文件
    try:
        with open(p2p_log_file, 'r', encoding='utf-8') as file:
            for line in file:
                ormatted_line = line.strip() \
                    .replace('OK', '<span style="color:green;">OK</span>') \
                    .replace('NS', '<span style="color:red;">NS</span>')  # NS 显示为红色
                p2p_lines.append(ormatted_line)

    except Exception as e:
        return JsonResponse({"error": f"Error reading {p2p_log_file}: {str(e)}"})

    # 解析 matrix.log 文件
    try:
        with open(matrix_log_file, 'r', encoding='utf-8') as file:
            for line in file:
                formatted_line = line.strip() \
                    .replace('NV18', '<span style="color:green;">NV18</span>') \
                    .replace('NV17', '<span style="color:red;">NV17</span>')
                matrix_lines.append(formatted_line)

    except Exception as e:
        return JsonResponse({"error": f"Error reading {matrix_log_file}: {str(e)}"})

    return JsonResponse({
        "topo_p2p": p2p_lines,
        "topo_matrix": matrix_lines
    })