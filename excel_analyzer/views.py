import re
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from django.core import signing
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

try:
    from openpyxl import Workbook, load_workbook
except Exception:  # pragma: no cover - handled in runtime error message
    Workbook = None
    load_workbook = None


HEADER_ALIASES = {
    "material_code": [
        "物料编码",
        "物料代码",
        "物料号",
        "料号",
        "物料编号",
        "编码",
        "物料",
        "materialcode",
        "material_code",
    ],
    "material_name": [
        "物料名称",
        "名称",
        "品名",
        "materialname",
        "material_name",
    ],
    "spec_model": [
        "规格型号",
        "规格",
        "型号",
        "spec",
        "model",
    ],
    "purchase_unit": [
        "采购单位",
        "单位",
        "unit",
        "采购单位名称",
    ],
    "purchase_date": [
        "采购日期",
        "日期",
        "业务日期",
        "单据日期",
    ],
    "supplier": [
        "供应商",
        "供应商名称",
        "供应商全称",
    ],
    "material_category": [
        "物料类别",
        "物料分类",
        "类别",
        "分类",
    ],
    "document_status": [
        "单据状态",
        "状态",
    ],
    "close_status": [
        "关闭状态",
        "关闭",
        "关闭标志",
    ],
    "quantity": [
        "采购数量",
        "数量",
        "qty",
        "数量(pcs)",
        "数量pcs",
        "pcs",
        "数量(个)",
        "数量（pcs）",
        "数量（个）",
    ],
    "unit_price": [
        "含税单价",
        "单价",
        "含税单价(元)",
        "未税单价",
        "价格",
        "单价(元)",
        "单价（元）",
        "unitprice",
        "unit_price",
        "price",
        "单价（含税）",
        "单价（未税）",
    ],
    "amount": [
        "含税合计",
        "金额",
        "总金额",
        "合计",
        "小计",
        "金额(元)",
        "金额（元）",
        "总价",
        "total",
        "amount",
    ],
}

COOKIE_LAST_PATH = "excel_analyzer_last_path"
COOKIE_LAST_NAME = "excel_analyzer_last_name"
COOKIE_SALT = "excel_analyzer_path_v1"


def _normalize_header(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    return re.sub(r"[\s\-_()（）\[\]{}]", "", text)


def _normalize_code(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def _to_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _to_number(value: Any) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    text = text.replace(",", "")
    text = text.replace("￥", "").replace("¥", "").replace("元", "")
    try:
        return float(text)
    except ValueError:
        return None


def _build_header_map(headers: Iterable[Any]) -> Dict[str, int]:
    alias_to_field: Dict[str, str] = {}
    for field, aliases in HEADER_ALIASES.items():
        for alias in aliases:
            alias_to_field[_normalize_header(alias)] = field

    index_by_field: Dict[str, int] = {}
    for idx, header in enumerate(headers):
        normalized = _normalize_header(header)
        field = alias_to_field.get(normalized)
        if field and field not in index_by_field:
            index_by_field[field] = idx
    return index_by_field


def _coalesce_values(
    qty: Optional[float],
    unit_price: Optional[float],
    amount: Optional[float],
) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    if amount is None and qty is not None and unit_price is not None:
        amount = qty * unit_price
    if unit_price is None and qty is not None and qty != 0 and amount is not None:
        unit_price = amount / qty
    return qty, unit_price, amount


def _extract_rows(rows: List[Tuple[Any, ...]]) -> Tuple[List[Dict[str, Any]], List[str], Dict[str, int]]:
    if not rows:
        return [], ["Excel 为空，未找到任何数据。"], {}

    header_row = rows[0]
    index_by_field = _build_header_map(header_row)
    warnings: List[str] = []

    if "material_code" not in index_by_field:
        return [], ["未找到“物料编码”列，请检查表头名称。"], index_by_field

    extracted: List[Dict[str, Any]] = []

    for row_index, row in enumerate(rows[1:], start=2):
        if not any(cell is not None and str(cell).strip() for cell in row):
            continue

        code = _normalize_code(row[index_by_field["material_code"]])
        if not code:
            continue

        qty = _to_number(row[index_by_field["quantity"]]) if "quantity" in index_by_field else None
        unit_price = _to_number(row[index_by_field["unit_price"]]) if "unit_price" in index_by_field else None
        amount = _to_number(row[index_by_field["amount"]]) if "amount" in index_by_field else None
        qty, unit_price, amount = _coalesce_values(qty, unit_price, amount)

        extracted.append(
            {
                "row_index": row_index,
                "code": code,
                "purchase_date": _to_text(row[index_by_field["purchase_date"]])
                if "purchase_date" in index_by_field
                else "",
                "supplier": _to_text(row[index_by_field["supplier"]])
                if "supplier" in index_by_field
                else "",
                "material_category": _to_text(row[index_by_field["material_category"]])
                if "material_category" in index_by_field
                else "",
                "document_status": _to_text(row[index_by_field["document_status"]])
                if "document_status" in index_by_field
                else "",
                "close_status": _to_text(row[index_by_field["close_status"]])
                if "close_status" in index_by_field
                else "",
                "material_name": _to_text(row[index_by_field["material_name"]])
                if "material_name" in index_by_field
                else "",
                "spec_model": _to_text(row[index_by_field["spec_model"]])
                if "spec_model" in index_by_field
                else "",
                "purchase_unit": _to_text(row[index_by_field["purchase_unit"]])
                if "purchase_unit" in index_by_field
                else "",
                "qty": qty,
                "unit_price": unit_price,
                "amount": amount,
            }
        )

    if not extracted:
        warnings.append("未读取到有效数据行，请检查表格内容。")

    return extracted, warnings, index_by_field


def _fmt_number(value: Optional[float]) -> str:
    if value is None:
        return "-"
    return f"{value:,.4f}".rstrip("0").rstrip(".")


def _save_upload_to_temp(upload_file) -> Path:
    suffix = Path(upload_file.name).suffix or ".xlsx"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        for chunk in upload_file.chunks():
            tmp.write(chunk)
        return Path(tmp.name)


def _build_export_workbook(
    material_code: str,
    summary: Dict[str, Any],
    raw_rows: List[Dict[str, Any]],
    abnormal_rows: List[Dict[str, Any]],
) -> Workbook:
    wb = Workbook()
    ws_summary = wb.active
    ws_summary.title = "汇总"
    ws_summary.append(["物料编码", material_code])
    ws_summary.append(["采购数量总和", summary["qty_sum"]])
    ws_summary.append(["采购总金额", summary["amount_sum"]])
    ws_summary.append(["平均含税单价", summary["avg_unit_price"]])
    ws_summary.append(["最低含税单价", summary["unit_price_min"]])
    ws_summary.column_dimensions["A"].width = 18
    ws_summary.column_dimensions["B"].width = 22

    ws_detail = wb.create_sheet(title="明细")
    ws_detail.column_dimensions["A"].width = 16
    ws_detail.column_dimensions["B"].width = 22
    ws_detail.column_dimensions["C"].width = 22
    ws_detail.column_dimensions["D"].width = 14
    ws_detail.column_dimensions["E"].width = 14
    ws_detail.column_dimensions["F"].width = 14
    ws_detail.column_dimensions["G"].width = 16
    ws_detail.append(
        [
            "物料编码",
            "物料名称",
            "规格型号",
            "采购单位",
            "采购数量",
            "含税单价",
            "含税合计",
        ]
    )
    for row in raw_rows:
        ws_detail.append(
            [
                row["code"],
                row["material_name"],
                row["spec_model"],
                row["purchase_unit"],
                row["qty"],
                row["unit_price"],
                row["amount"],
            ]
        )
    ws_detail.append(
        [
            "总计",
            "",
            "",
            "",
            summary["qty_sum"],
            "",
            summary["amount_sum"],
        ]
    )

    ws_abnormal = wb.create_sheet(title="异常数据")
    ws_abnormal.column_dimensions["A"].width = 16
    ws_abnormal.column_dimensions["B"].width = 22
    ws_abnormal.column_dimensions["C"].width = 22
    ws_abnormal.column_dimensions["D"].width = 14
    ws_abnormal.column_dimensions["E"].width = 14
    ws_abnormal.column_dimensions["F"].width = 14
    ws_abnormal.column_dimensions["G"].width = 16
    ws_abnormal.append(
        [
            "物料编码",
            "物料名称",
            "规格型号",
            "采购单位",
            "采购数量",
            "含税单价",
            "含税合计",
        ]
    )
    for row in abnormal_rows:
        ws_abnormal.append(
            [
                row["code"],
                row["material_name"],
                row["spec_model"],
                row["purchase_unit"],
                row["qty"],
                row["unit_price"],
                row["amount"],
            ]
        )
    return wb


def _sign_path(path: str) -> str:
    return signing.dumps(path, salt=COOKIE_SALT)


def _unsign_path(value: str) -> Optional[str]:
    try:
        return signing.loads(value, salt=COOKIE_SALT)
    except signing.BadSignature:
        return None


def _most_common_text(rows: List[Dict[str, Any]], key: str) -> str:
    counts: Dict[str, int] = {}
    for row in rows:
        value = (row.get(key) or "").strip()
        if not value:
            continue
        counts[value] = counts.get(value, 0) + 1
    if not counts:
        return ""
    return max(counts.items(), key=lambda item: item[1])[0]


def _dominant_pair_rows(rows: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Tuple[str, str]]:
    if not rows:
        return [], [], ("", "")
    pair_stats: Dict[Tuple[str, str], Dict[str, float]] = {}
    for row in rows:
        pair = (row["spec_model"], row["purchase_unit"])
        stats = pair_stats.setdefault(pair, {"count": 0.0, "qty": 0.0})
        stats["count"] += 1
        stats["qty"] += row["qty"] or 0.0
    dominant_pair = max(pair_stats.items(), key=lambda item: (item[1]["count"], item[1]["qty"]))[0]
    filtered = [row for row in rows if (row["spec_model"], row["purchase_unit"]) == dominant_pair]
    abnormal = [row for row in rows if (row["spec_model"], row["purchase_unit"]) != dominant_pair]
    return filtered, abnormal, dominant_pair


def excel_analyzer(request: HttpRequest) -> HttpResponse:
    context: Dict[str, Any] = {
        "results": None,
        "errors": [],
        "warnings": [],
        "source_name": "",
        "row_count": 0,
        "columns_found": [],
        "material_code": "",
        "raw_rows": [],
        "abnormal_rows": [],
        "matched_count": 0,
        "cached_file_path": "",
        "cached_file_name": "",
        "has_cached_file": False,
    }

    cookie_path_raw = request.COOKIES.get(COOKIE_LAST_PATH, "")
    cookie_path = _unsign_path(cookie_path_raw) if cookie_path_raw else None
    cookie_name_raw = request.COOKIES.get(COOKIE_LAST_NAME, "")
    cookie_name = _unsign_path(cookie_name_raw) if cookie_name_raw else None
    if cookie_path and Path(cookie_path).exists():
        context["cached_file_path"] = cookie_path
        context["cached_file_name"] = cookie_name or Path(cookie_path).name
        context["has_cached_file"] = True

    if request.method == "POST":
        if load_workbook is None:
            context["errors"].append("未安装 openpyxl，无法解析 Excel。请先安装依赖。")
            return render(request, "excel_analyzer/excel_analyzer.html", context)

        upload_file = request.FILES.get("excel_file")
        file_path = request.POST.get("file_path", "").strip()
        material_code = request.POST.get("material_code", "").strip()
        cached_file_path = request.POST.get("cached_file_path", "").strip()
        cached_file_name = request.POST.get("cached_file_name", "").strip()
        context["material_code"] = material_code

        workbook_source: Any = None
        source_name = ""
        cookie_to_set: Optional[str] = None
        cookie_name_to_set: Optional[str] = None

        if upload_file:
            temp_path = _save_upload_to_temp(upload_file)
            workbook_source = temp_path
            source_name = upload_file.name
            context["cached_file_path"] = str(temp_path)
            context["cached_file_name"] = upload_file.name
            context["has_cached_file"] = True
            cookie_to_set = str(temp_path)
            cookie_name_to_set = upload_file.name
        elif file_path:
            path = Path(file_path)
            if not path.exists():
                context["errors"].append(f"文件不存在：{file_path}")
                return render(request, "excel_analyzer/excel_analyzer.html", context)
            workbook_source = path
            source_name = str(path)
            context["cached_file_path"] = str(path)
            context["cached_file_name"] = path.name
            context["has_cached_file"] = True
            cookie_to_set = str(path)
            cookie_name_to_set = path.name
        else:
            if cached_file_path and Path(cached_file_path).exists():
                workbook_source = Path(cached_file_path)
                source_name = cached_file_path
                context["cached_file_path"] = cached_file_path
                context["cached_file_name"] = cached_file_name or Path(cached_file_path).name
                context["has_cached_file"] = True
            elif cookie_path and Path(cookie_path).exists():
                workbook_source = Path(cookie_path)
                source_name = cookie_path
                context["cached_file_path"] = cookie_path
                context["cached_file_name"] = cookie_name or Path(cookie_path).name
                context["has_cached_file"] = True
            else:
                context["errors"].append("请上传 Excel 文件，或填写本地文件路径。")
                return render(request, "excel_analyzer/excel_analyzer.html", context)

        try:
            workbook = load_workbook(workbook_source, data_only=True)
        except Exception as exc:
            context["errors"].append(f"Excel 读取失败：{exc}")
            return render(request, "excel_analyzer/excel_analyzer.html", context)

        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        extracted, warnings, index_by_field = _extract_rows(rows)

        context["warnings"] = warnings
        context["source_name"] = source_name
        context["row_count"] = max(len(rows) - 1, 0)
        context["columns_found"] = sorted(index_by_field.keys())

        if not material_code:
            context["warnings"].append("请输入物料编码后再查询。")
            response = render(request, "excel_analyzer/excel_analyzer.html", context)
            if cookie_to_set:
                response.set_cookie(COOKIE_LAST_PATH, _sign_path(cookie_to_set), httponly=True)
                if cookie_name_to_set:
                    response.set_cookie(COOKIE_LAST_NAME, _sign_path(cookie_name_to_set), httponly=True)
            return response

        matched = [row for row in extracted if row["code"] == material_code]
        context["matched_count"] = len(matched)

        filtered = matched
        dominant_pair = None
        abnormal_rows: List[Dict[str, Any]] = []
        if matched:
            pair_stats: Dict[Tuple[str, str], Dict[str, float]] = {}
            for row in matched:
                pair = (row["spec_model"], row["purchase_unit"])
                stats = pair_stats.setdefault(pair, {"count": 0.0, "qty": 0.0})
                stats["count"] += 1
                stats["qty"] += row["qty"] or 0.0
            dominant_pair = max(
                pair_stats.items(),
                key=lambda item: (item[1]["count"], item[1]["qty"]),
            )[0]
            filtered = [
                row for row in matched if (row["spec_model"], row["purchase_unit"]) == dominant_pair
            ]
            abnormal_rows = [
                row for row in matched if (row["spec_model"], row["purchase_unit"]) != dominant_pair
            ]
            if len(filtered) != len(matched):
                ignored = len(matched) - len(filtered)
                context["warnings"].append(
                    f"已忽略 {ignored} 行异常采购单位/规格型号数据，仅统计规格型号“{dominant_pair[0] or '-'}”"
                    f"、采购单位“{dominant_pair[1] or '-'}”。"
                )

        qty_sum = sum(row["qty"] or 0 for row in filtered)
        amount_sum = sum(row["amount"] or 0 for row in filtered)
        unit_prices = [row["unit_price"] for row in filtered if row["unit_price"] is not None]
        unit_price_min = min(unit_prices) if unit_prices else None
        avg_unit_price = amount_sum / qty_sum if qty_sum else None

        summary = {
            "qty_sum": qty_sum,
            "amount_sum": amount_sum,
            "avg_unit_price": avg_unit_price,
            "unit_price_min": unit_price_min,
        }

        raw_rows = [
            {
                **row,
                "qty_display": _fmt_number(row["qty"]),
                "unit_price_display": _fmt_number(row["unit_price"]),
                "amount_display": _fmt_number(row["amount"]),
            }
            for row in filtered
        ]
        abnormal_rows_display = [
            {
                **row,
                "qty_display": _fmt_number(row["qty"]),
                "unit_price_display": _fmt_number(row["unit_price"]),
                "amount_display": _fmt_number(row["amount"]),
            }
            for row in abnormal_rows
        ]

        if request.POST.get("action") == "export":
            if Workbook is None:
                context["errors"].append("未安装 openpyxl，无法导出 Excel。")
                return render(request, "excel_analyzer/excel_analyzer.html", context)
            wb = _build_export_workbook(material_code, summary, raw_rows, abnormal_rows_display)
            response = HttpResponse(
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            response["Content-Disposition"] = (
                f"attachment; filename=material_{material_code}_summary.xlsx"
            )
            wb.save(response)
            if cookie_to_set:
                response.set_cookie(COOKIE_LAST_PATH, _sign_path(cookie_to_set), httponly=True)
                if cookie_name_to_set:
                    response.set_cookie(COOKIE_LAST_NAME, _sign_path(cookie_name_to_set), httponly=True)
            return response

        context["results"] = {
            **summary,
            "qty_sum_display": _fmt_number(qty_sum),
            "amount_sum_display": _fmt_number(amount_sum),
            "avg_unit_price_display": _fmt_number(avg_unit_price),
            "unit_price_min_display": _fmt_number(unit_price_min),
            "spec_model": dominant_pair[0] if dominant_pair else "",
            "purchase_unit": dominant_pair[1] if dominant_pair else "",
        }

        context["raw_rows"] = raw_rows
        context["abnormal_rows"] = abnormal_rows_display
        context["detail_totals"] = {
            "qty_sum_display": _fmt_number(qty_sum),
            "amount_sum_display": _fmt_number(amount_sum),
        }

        response = render(request, "excel_analyzer/excel_analyzer.html", context)
        if cookie_to_set:
            response.set_cookie(COOKIE_LAST_PATH, _sign_path(cookie_to_set), httponly=True)
            if cookie_name_to_set:
                response.set_cookie(COOKIE_LAST_NAME, _sign_path(cookie_name_to_set), httponly=True)
        return response

    return render(request, "excel_analyzer/excel_analyzer.html", context)


def excel_analyzer_summary(request: HttpRequest) -> HttpResponse:
    context: Dict[str, Any] = {
        "results": [],
        "errors": [],
        "warnings": [],
        "source_name": "",
        "row_count": 0,
        "columns_found": [],
        "material_code": "",
        "abnormal_rows": [],
        "cached_file_path": "",
        "cached_file_name": "",
        "has_cached_file": False,
        "abnormal_count": 0,
    }

    cookie_path_raw = request.COOKIES.get(COOKIE_LAST_PATH, "")
    cookie_path = _unsign_path(cookie_path_raw) if cookie_path_raw else None
    cookie_name_raw = request.COOKIES.get(COOKIE_LAST_NAME, "")
    cookie_name = _unsign_path(cookie_name_raw) if cookie_name_raw else None
    if cookie_path and Path(cookie_path).exists():
        context["cached_file_path"] = cookie_path
        context["cached_file_name"] = cookie_name or Path(cookie_path).name
        context["has_cached_file"] = True

    if request.method == "POST":
        if load_workbook is None:
            context["errors"].append("未安装 openpyxl，无法解析 Excel。请先安装依赖。")
            return render(request, "excel_analyzer/excel_analyzer_summary.html", context)

        upload_file = request.FILES.get("excel_file")
        file_path = request.POST.get("file_path", "").strip()
        cached_file_path = request.POST.get("cached_file_path", "").strip()
        cached_file_name = request.POST.get("cached_file_name", "").strip()

        workbook_source: Any = None
        source_name = ""
        cookie_to_set: Optional[str] = None
        cookie_name_to_set: Optional[str] = None

        if upload_file:
            temp_path = _save_upload_to_temp(upload_file)
            workbook_source = temp_path
            source_name = upload_file.name
            context["cached_file_path"] = str(temp_path)
            context["cached_file_name"] = upload_file.name
            context["has_cached_file"] = True
            cookie_to_set = str(temp_path)
            cookie_name_to_set = upload_file.name
        elif file_path:
            path = Path(file_path)
            if not path.exists():
                context["errors"].append(f"文件不存在：{file_path}")
                return render(request, "excel_analyzer/excel_analyzer_summary.html", context)
            workbook_source = path
            source_name = str(path)
            context["cached_file_path"] = str(path)
            context["cached_file_name"] = path.name
            context["has_cached_file"] = True
            cookie_to_set = str(path)
            cookie_name_to_set = path.name
        else:
            if cached_file_path and Path(cached_file_path).exists():
                workbook_source = Path(cached_file_path)
                source_name = cached_file_path
                context["cached_file_path"] = cached_file_path
                context["cached_file_name"] = cached_file_name or Path(cached_file_path).name
                context["has_cached_file"] = True
            elif cookie_path and Path(cookie_path).exists():
                workbook_source = Path(cookie_path)
                source_name = cookie_path
                context["cached_file_path"] = cookie_path
                context["cached_file_name"] = cookie_name or Path(cookie_path).name
                context["has_cached_file"] = True
            else:
                context["errors"].append("请上传 Excel 文件，或填写本地文件路径。")
                return render(request, "excel_analyzer/excel_analyzer_summary.html", context)

        try:
            workbook = load_workbook(workbook_source, data_only=True)
        except Exception as exc:
            context["errors"].append(f"Excel 读取失败：{exc}")
            return render(request, "excel_analyzer/excel_analyzer_summary.html", context)

        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))
        extracted, warnings, index_by_field = _extract_rows(rows)

        context["warnings"] = warnings
        context["source_name"] = source_name
        context["row_count"] = max(len(rows) - 1, 0)
        context["columns_found"] = sorted(index_by_field.keys())

        results: List[Dict[str, Any]] = []
        abnormal_rows: List[Dict[str, Any]] = []

        by_code: Dict[str, List[Dict[str, Any]]] = {}
        for row in extracted:
            by_code.setdefault(row["code"], []).append(row)

        for code, code_rows in by_code.items():
            filtered, abnormal, _dominant = _dominant_pair_rows(code_rows)
            if abnormal:
                abnormal_rows.extend(abnormal)
            if not filtered:
                continue
            qty_sum = sum(row["qty"] or 0 for row in filtered)
            amount_sum = sum(row["amount"] or 0 for row in filtered)
            material_name = _most_common_text(filtered, "material_name")
            material_category = _most_common_text(filtered, "material_category")
            results.append(
                {
                    "code": code,
                    "material_name": material_name,
                    "material_category": material_category,
                    "qty_sum": qty_sum,
                    "amount_sum": amount_sum,
                    "qty_sum_display": _fmt_number(qty_sum),
                    "amount_sum_display": _fmt_number(amount_sum),
                }
            )

        results.sort(key=lambda x: x["code"])
        context["results"] = results
        context["abnormal_rows"] = [
            {
                **row,
                "qty_display": _fmt_number(row["qty"]),
                "unit_price_display": _fmt_number(row["unit_price"]),
                "amount_display": _fmt_number(row["amount"]),
            }
            for row in abnormal_rows
        ]
        context["abnormal_count"] = len(abnormal_rows)
        if abnormal_rows:
            context["warnings"].append(f"已识别并排除 {len(abnormal_rows)} 行异常数据。")

        response = render(request, "excel_analyzer/excel_analyzer_summary.html", context)
        if cookie_to_set:
            response.set_cookie(COOKIE_LAST_PATH, _sign_path(cookie_to_set), httponly=True)
            if cookie_name_to_set:
                response.set_cookie(COOKIE_LAST_NAME, _sign_path(cookie_name_to_set), httponly=True)
        return response

    return render(request, "excel_analyzer/excel_analyzer_summary.html", context)
