# -*- coding: utf-8 -*-
import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


@dataclass
class ResourceSummary:
    total: int
    limit: int
    percent: float
    exceeded: bool
    ranges: List[Tuple[int, int]]
    ranges_hex: List[Tuple[str, str]]
    total_h: str
    limit_h: str


RANGE_PATTERNS = [
    ("direct", re.compile(r"\b(io|mem|prefmem)\s+0x([0-9a-fA-F]+)-0x([0-9a-fA-F]+)", re.I)),
    ("io_ports_range", re.compile(r"\bI/O\s+ports\s+at\s+(?:0x)?([0-9a-fA-F]+)-(?:0x)?([0-9a-fA-F]+)", re.I)),
    ("mem_range", re.compile(r"\bMemory\s+at\s+(?:0x)?([0-9a-fA-F]+)-(?:0x)?([0-9a-fA-F]+)", re.I)),
    ("prefmem_range", re.compile(r"\bPrefetchable\s+memory\s+at\s+(?:0x)?([0-9a-fA-F]+)-(?:0x)?([0-9a-fA-F]+)", re.I)),
    ("io_bridge", re.compile(r"\bI/?O\s+behind\s+bridge:\s*(?:0x)?([0-9a-fA-F]+)-(?:0x)?([0-9a-fA-F]+)", re.I)),
    ("mem_bridge", re.compile(r"\bMemory\s+behind\s+bridge:\s*(?:0x)?([0-9a-fA-F]+)-(?:0x)?([0-9a-fA-F]+)", re.I)),
    ("prefmem_bridge", re.compile(r"\bPrefetchable\s+memory\s+behind\s+bridge:\s*(?:0x)?([0-9a-fA-F]+)-(?:0x)?([0-9a-fA-F]+)", re.I)),
]

SIZE_PATTERNS = [
    ("io", re.compile(r"\bI/O\s+ports\s+at\s+(?:0x)?([0-9a-fA-F]+)\s+\[size=([0-9a-fA-F]+[kKmMgGtT]?[bB]?)\]", re.I)),
    ("mem", re.compile(r"\bMemory\s+at\s+(?:0x)?([0-9a-fA-F]+).*?\[size=([0-9a-fA-F]+[kKmMgGtT]?[bB]?)\]", re.I)),
]


def parse_limit(value: str, default: int) -> int:
    if not value:
        return default
    raw = value.strip().lower().replace(",", "")
    if raw.startswith("0x"):
        return int(raw, 16)
    unit_map = {"k": 1024, "kb": 1024, "m": 1024**2, "mb": 1024**2, "g": 1024**3, "gb": 1024**3}
    for unit, factor in unit_map.items():
        if raw.endswith(unit):
            number = raw[:-len(unit)].strip()
            return int(float(number) * factor)
    return int(raw)


def parse_size(value: str) -> int:
    return parse_limit(value, 0)


def format_bytes(num: int) -> str:
    if num < 1024:
        return f"{num} B"
    for unit in ["KB", "MB", "GB", "TB"]:
        num /= 1024.0
        if num < 1024:
            return f"{num:.2f} {unit}"
    return f"{num:.2f} PB"


def merge_ranges(ranges: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    if not ranges:
        return []
    ranges = sorted(ranges, key=lambda item: (item[0], item[1]))
    merged = [ranges[0]]
    for start, end in ranges[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end + 1:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged


def parse_ranges(text: str, include_bridge: bool = True) -> Dict[str, List[Tuple[int, int]]]:
    resources = {"io": [], "mem": [], "prefmem": []}
    for line in text.splitlines():
        lower_line = line.lower()
        if "[size=" in lower_line and "[disabled]" not in lower_line:
            for kind, pattern in SIZE_PATTERNS:
                for match in pattern.finditer(line):
                    start_hex, size_raw = match.group(1), match.group(2)
                    size = parse_size(size_raw)
                    if size <= 0:
                        continue
                    start = int(start_hex, 16)
                    end = start + size - 1
                    if kind == "mem":
                        if "prefetchable" in lower_line and "non-prefetchable" not in lower_line:
                            kind = "prefmem"
                    resources[kind].append((start, end))

        for label, pattern in RANGE_PATTERNS:
            if not include_bridge and label in ("io_bridge", "mem_bridge", "prefmem_bridge"):
                continue
            for match in pattern.finditer(line):
                if label == "direct":
                    kind = match.group(1).lower()
                    start_hex, end_hex = match.group(2), match.group(3)
                elif label in ("io_ports_range", "io_bridge"):
                    kind = "io"
                    start_hex, end_hex = match.group(1), match.group(2)
                elif label in ("mem_range", "mem_bridge"):
                    kind = "mem"
                    start_hex, end_hex = match.group(1), match.group(2)
                elif label in ("prefmem_range", "prefmem_bridge"):
                    kind = "prefmem"
                    start_hex, end_hex = match.group(1), match.group(2)
                else:
                    continue
                start = int(start_hex, 16)
                end = int(end_hex, 16)
                if start <= end:
                    resources[kind].append((start, end))
    return resources


def parse_bridge_limits(text: str) -> Dict[str, int]:
    bridge_ranges = {"io": [], "mem": [], "prefmem": []}
    for line in text.splitlines():
        if "[disabled]" in line.lower():
            continue
        for label, pattern in RANGE_PATTERNS:
            if label not in ("io_bridge", "mem_bridge", "prefmem_bridge"):
                continue
            for match in pattern.finditer(line):
                if label == "io_bridge":
                    kind = "io"
                elif label == "mem_bridge":
                    kind = "mem"
                else:
                    kind = "prefmem"
                start = int(match.group(1), 16)
                end = int(match.group(2), 16)
                if start <= end:
                    bridge_ranges[kind].append((start, end))

    limits = {}
    for kind, ranges in bridge_ranges.items():
        merged = merge_ranges(ranges)
        limits[kind] = sum(end - start + 1 for start, end in merged)
    return limits


def build_summary(ranges: List[Tuple[int, int]], limit: int) -> ResourceSummary:
    merged = merge_ranges(ranges)
    total = sum(end - start + 1 for start, end in merged)
    percent = (total / limit * 100) if limit > 0 else 0
    ranges_hex = [(f"{start:08x}", f"{end:08x}") for start, end in merged]
    return ResourceSummary(
        total=total,
        limit=limit,
        percent=percent,
        exceeded=limit > 0 and total > limit,
        ranges=merged,
        ranges_hex=ranges_hex,
        total_h=format_bytes(total),
        limit_h=format_bytes(limit),
    )


def pcie_io(request: HttpRequest) -> HttpResponse:
    context = {
        "summary": None,
        "limits": {
            "io": "",
            "mem": "",
            "prefmem": "",
        },
        "errors": [],
        "resource_labels": [("io", "IO"), ("mem", "MEM"), ("prefmem", "Prefetchable MEM")],
    }

    if request.method == "POST":
        upload = request.FILES.get("log_file")
        if not upload:
            context["errors"].append("请先选择 lspci -vv/vvnn 输出文件（如 lspci_vvnn.log）。")
        else:
            raw = upload.read()
            text = None
            for encoding in ["utf-8", "utf-8-sig", "gbk", "latin-1"]:
                try:
                    text = raw.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            if text is None:
                text = raw.decode("utf-8", errors="ignore")

            auto_limits = parse_bridge_limits(text)
            limits = {
                "io": parse_limit(request.POST.get("io_limit", ""), auto_limits.get("io", 0)),
                "mem": parse_limit(request.POST.get("mem_limit", ""), auto_limits.get("mem", 0)),
                "prefmem": parse_limit(request.POST.get("prefmem_limit", ""), auto_limits.get("prefmem", 0)),
            }
            context["limits"] = {
                "io": request.POST.get("io_limit", "") or (f"0x{auto_limits['io']:x}" if auto_limits.get("io") else ""),
                "mem": request.POST.get("mem_limit", "") or (f"0x{auto_limits['mem']:x}" if auto_limits.get("mem") else ""),
                "prefmem": request.POST.get("prefmem_limit", "") or (f"0x{auto_limits['prefmem']:x}" if auto_limits.get("prefmem") else ""),
            }

            parsed = parse_ranges(text, include_bridge=False)
            summary = {
                "io": build_summary(parsed["io"], limits["io"]),
                "mem": build_summary(parsed["mem"], limits["mem"]),
                "prefmem": build_summary(parsed["prefmem"], limits["prefmem"]),
            }
            context["summary"] = summary
            if not (parsed["io"] or parsed["mem"] or parsed["prefmem"]):
                context["errors"].append("未在日志中识别到 IO / MEM 资源区间，请确认文件内容是否包含资源范围。")
            context["summary_rows"] = [
                (label, summary[key]) for key, label in context["resource_labels"]
            ]
    elif context["resource_labels"]:
        context["summary_rows"] = [
            (label, None) for key, label in context["resource_labels"]
        ]

    return render(request, "DeliveryTool/pcie_io.html", context)
