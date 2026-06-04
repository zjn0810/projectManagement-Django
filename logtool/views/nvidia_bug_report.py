# -*- coding: utf-8 -*-
from django.http import JsonResponse
import os
import re
from datetime import datetime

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

def convert_timestamp(line):
    """
    将 'Mar 16 19:52:46' 格式转换为 '3月16日 19:52'
    """
    match = re.match(r'^(\w{3})\s+(\d{1,2})\s+(\d{2}):(\d{2}):(\d{2})', line)
    if match:
        month_str, day, hour, minute, _ = match.groups()
        month_map = {
            "Jan": "1", "Feb": "2", "Mar": "3", "Apr": "4", "May": "5", "Jun": "6",
            "Jul": "7", "Aug": "8", "Sep": "9", "Oct": "10", "Nov": "11", "Dec": "12"
        }
        month = month_map.get(month_str, month_str)  # 转换英文月份为数字
        return re.sub(
            r'^(\w{3})\s+(\d{1,2})\s+(\d{2}):(\d{2}):(\d{2})',
            f'{month}月{day}日 {hour}:{minute}',
            line
        )
    return line


def nvidia_bug_report_view(request):
    directory = request.GET.get('directory', '')
    if not directory or not os.path.exists(directory):
        return JsonResponse({'error': 'Invalid directory path or directory does not exist.'})

    log_file_path = os.path.join(directory, 'nvidia-bug-report.log')
    if not os.path.exists(log_file_path):
        return JsonResponse({'error': f'File not found: {log_file_path}'})

    try:
        with open(log_file_path, 'r', encoding='utf-8', errors='ignore') as file:
            log_lines = file.readlines()

        # 需要高亮的关键字
        highlight_patterns = [
            (r'(NVRM)', 'green'),
            (r'(SXid)', 'orange'),
            (r'(Xid)', 'red'),
            (r'(An uncorrectable double bit error \(DBE\) has been detected on GPU)', 'red'),
            (r'(Row Remapper Error)', 'blue'),
            (r'(Row Remapper)', 'teal'),
            #(r'(nvidia-nvswitch)',"sienna"),
            (r'(MMU Fault)', 'orange'),
            (r'(GPU has fallen off the bus)', 'red',),
        ]

        # 用于存储每个日志段落的内容
        kern_log_lines = []  # 存储 kern.log 部分
        dmesg_log_lines = []  # 存储 dmesg: 部分
        current_part = None  # 标记当前扫描的部分（kern.log 或 dmesg）

        # 处理日志内容
        for line in log_lines:
            # 如果遇到 /var/log/kern.log 开始扫描
            if "/var/log/kern.log" in line:
                current_part = 'kern.log'
                continue  # 跳过这一行
            # 如果遇到 /var/log/dmesg: 开始扫描
            elif "/var/log/dmesg:" in line:
                current_part = 'dmesg'
                continue  # 跳过这一行
            # 如果遇到分隔符，停止当前部分
            elif "____________________________________________" in line:
                current_part = None

            # 检查是否需要处理当前行
            if current_part:
                # 转换时间格式
                line = convert_timestamp(line)

                # 去除主机名部分，匹配类似 'Mar 16 19:52:46 主机名 kernel: ...'
                line = re.sub(r'(^\d{1,2}月\d{1,2}日 \d{2}:\d{2})\s+[\w\-\.]+\s+(kernel:)', r'\1 \2', line)

                # 只保留包含关键字的行
                if any(re.search(pattern, line) for pattern, _ in highlight_patterns):
                    # 关键字高亮
                    for pattern, color in highlight_patterns:
                        line = re.sub(pattern, rf'<strong style="color: {color};">\1</strong>', line)

                    # 根据当前部分保存日志
                    if current_part == 'kern.log':
                        kern_log_lines.append(line.strip())
                    elif current_part == 'dmesg':
                        dmesg_log_lines.append(line.strip())

        # 组合最终的输出内容
        filtered_lines = []
        if kern_log_lines:
            filtered_lines.append("<h3><em>=== Log from /var/log/kern.log ===</em></h3>")
            filtered_lines.extend(kern_log_lines)

        if dmesg_log_lines:
            filtered_lines.append("<h3><em>=== Log from /var/log/dmesg ===</em></h3>")
            filtered_lines.extend(dmesg_log_lines)

        return JsonResponse({'logs': filtered_lines})

    except Exception as e:
        return JsonResponse({'error': str(e)})