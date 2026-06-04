# -*- coding: utf-8 -*-
import os
import re
from django.http import JsonResponse

def analyze_lsmod(request):
    directory = request.GET.get('directory', '/path/to/logs')
    log_file = os.path.join(directory, 'lsmod.log')

    if not os.path.exists(log_file):
        return JsonResponse({"error": f"File {log_file} not found."})

    nouveau_lines = []
    nvidia_lines = []

    try:
        with open(log_file, 'r', encoding='utf-8') as file:
            for line in file:
                # 使用正则表达式忽略大小写进行查找
                if re.search(r'nouveau', line, re.IGNORECASE):
                    # 将nouveau高亮显示为红色（忽略大小写）
                    line = re.sub(r'nouveau', '<span class="text-danger">nouveau</span>', line, flags=re.IGNORECASE)
                    nouveau_lines.append(line.strip())
                elif re.search(r'nvidia', line, re.IGNORECASE):
                    nvidia_lines.append(line.strip())

        return JsonResponse({
            "nouveau": nouveau_lines,
            "nvidia": nvidia_lines
        })

    except Exception as e:
        return JsonResponse({"error": str(e)})