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
# 颜色高亮规则（关键字 -> 颜色）
HIGHLIGHT_PATTERNS = {
    r'NVRM': 'green',
    r'Xid': 'red',
    r'SXid': 'green',
    r'Row Remapper Error': 'blue',
    r'MMU Fault': 'orange',
    r'Framebuffer': 'purple',
    r'GPU has fallen off the bus': 'red',
    r'An uncorrectable double bit error \(DBE\) has been detected on GPU in the framebuffer': 'red',
    r'Row Remapper': 'orange',
}

def highlight_keywords(line):
    """ 对日志行中的关键字进行高亮 """
    for pattern, color in HIGHLIGHT_PATTERNS.items():
        line = re.sub(
            pattern,
            rf'<strong style="color: {color};">{pattern}</strong>',
            line
        )
    return line

def dmesg_nvrm_view(request):
    """ 读取 dmesg.log 并返回高亮后的日志内容 """
    directory = request.GET.get('directory', '')
    if not directory or not os.path.exists(directory):
        return JsonResponse({'error': 'Invalid directory path or directory does not exist.'})

    log_file_path = os.path.join(directory, 'dmesg.log')
    if not os.path.exists(log_file_path):
        return JsonResponse({'error': f'File not found: {log_file_path}'})

    try:
        with open(log_file_path, 'r', encoding='utf-8', errors='ignore') as file:
            log_lines = file.readlines()

        filtered_lines = []
        for line in log_lines:
            if "NVRM" in line:  # 仅筛选包含 NVRM 的行
                filtered_lines.append(highlight_keywords(line.strip()))

        return JsonResponse({'logs': filtered_lines}, safe=False)  # 允许 HTML 解析
    except Exception as e:
        return JsonResponse({'error': str(e)})