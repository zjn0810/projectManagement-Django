# -*- coding: utf-8 -*-
from django.http import JsonResponse
import os
import re

# 颜色代码，可用于日志高亮：
# "red"         # 红色
# "orange"      # 橙色
# "green"       # 绿色
# "blue"        # 蓝色
# "purple"      # 紫色
# "brown"       # 棕色
# "crimson"     # 深红色
# "darkred"     # 深红色（比 crimson 更暗）
# "limegreen"   # 亮绿色
# "teal"        # 青色（蓝绿色）
# "gray"        # 灰色
# "yellow"      # 黄色
# "deepskyblue" # 深天蓝色
# "gold"        # 金色
# "darkblue"    # 深蓝色
# "pink"        # 粉色
# "cyan"        # 青色（比 teal 更亮）
# "magenta"     # 洋红色
# "indigo"      # 靛蓝色
# "salmon"      # 鲑鱼粉色
# "olive"       # 橄榄绿色
# "slategray"   # 石板灰色
# "darkorchid"  # 深兰花紫
# "firebrick"   # 火砖红
# "chocolate"   # 巧克力色
# "dodgerblue"  # 道奇蓝色
# "lawngreen"   # 草绿色
# "sienna"      # 赭色（棕红色）

def highlight_keywords(text):
    """
    在日志内容中高亮指定关键字
    """
    highlight_patterns = [
        (r'(successfully)', 'limegreen'),  # 成功
        (r'(active \(running\))', 'limegreen'),  # 运行中
        (r'(enabled)', 'limegreen'),  # 已启用
        (r'(error)', 'red'),  # 已启用
        (r'(NVSwitch fatal error)', 'red'),  # 已启用
    ]

    for pattern, color in highlight_patterns:
        text = re.sub(pattern, rf'<span style="color: {color}; font-weight: bold;">\1</span>', text,
                      flags=re.IGNORECASE)

    return text


def fetch_fabric_manager_logs(request):
    """
    读取 fabricmanager_process.log 和 fabricmanager_status.log 并返回高亮后的日志
    """
    directory = request.GET.get('directory', '')

    if not os.path.exists(directory):
        return JsonResponse({'error': 'Invalid directory path'}, status=400)

    logs = {}
    files = ['fabricmanager_process.log', 'fabricmanager_status.log']

    for file in files:
        file_path = os.path.join(directory, file)
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                log_content = f.read()
                logs[file] = highlight_keywords(log_content)  # 应用关键字高亮
        else:
            logs[file] = 'File not found'

    return JsonResponse({'logs': logs}, safe=False)  # safe=False 允许返回 HTML 格式