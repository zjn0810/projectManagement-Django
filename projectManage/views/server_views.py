from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from projectManage.forms import ServerAssetForm
from projectManage.models import Project, ServerAsset
from django.http import HttpResponseForbidden
from projectManage.services.server_service import (
    get_project_stats,
    get_sn_values,
    import_server_config,
    import_servers_from_table, preview_import_server_config,
)
import re
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from projectManage.models import UserPreference, Project
def can_modify_project(user, project):
    """
    超级管理员：全部权限
    普通用户：仅自己创建的项目
    """
    return user.is_superuser or project.created_by == user

def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, is_deleted=False)
    servers = project.servers.filter(is_deleted=False).order_by("sn")
    stats = get_project_stats(project)

    return render(
        request,
        "projectManage_v2/project_detail.html",
        {
            "project": project,
            "servers": servers,
            "stats": stats,
        },
    )

@login_required
def server_add(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    if not can_modify_project(request.user, project):
        return HttpResponseForbidden("仅项目创建者或超级管理员可以新增服务器。")

    form = ServerAssetForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        server = form.save(commit=False)
        server.project = project
        server.save()
        return redirect("pm_project_detail", pk=project.pk)

    return render(
        request,
        "projectManage_v2/server_form.html",
        {
            "form": form,
            "project": project,
            "title": "新增服务器",
        },
    )

def server_edit(request, project_pk, pk):
    project = get_object_or_404(
        Project,
        pk=project_pk,
        is_deleted=False,
    )

    server = get_object_or_404(
        ServerAsset,
        pk=pk,
        project=project,
        is_deleted=False,
    )

    form = ServerAssetForm(
        request.POST or None,
        instance=server,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect(
            "pm_server_detail",
            project_pk=project.pk,
            pk=server.pk,
        )

    return render(
        request,
        "projectManage_v2/server_form.html",
        {
            "form": form,
            "project": project,
            "server": server,
            "title": "编辑服务器",
        },
    )

@login_required
def server_import(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    if not can_modify_project(request.user, project):
        return HttpResponseForbidden("仅项目创建者或超级管理员可以导入服务器。")

    result = None
    error = None

    if request.method == "POST":
        upload = request.FILES.get("file")

        if not upload:
            error = "请选择CSV/XLS/XLSX文件"
        else:
            try:
                result = import_servers_from_table(project, upload)
            except ValueError as exc:
                error = str(exc)

    return render(
        request,
        "projectManage_v2/server_import.html",
        {
            "project": project,
            "result": result,
            "error": error,
        },
    )


@login_required
def server_config_import(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)

    if not can_modify_project(request.user, project):
        return HttpResponseForbidden("仅项目创建者或超级管理员可以导入配置。")

    result = None
    preview = None
    error = None

    if request.method == "POST":
        upload = request.FILES.get("file")
        action = request.POST.get("action", "import")

        if not upload:
            error = "请选择配置文件"
        else:
            try:
                if action == "preview":
                    preview = preview_import_server_config(project, upload)

                elif action == "import":
                    result = import_server_config(project, upload)

            except ValueError as exc:
                error = str(exc)

    return render(
        request,
        "projectManage_v2/server_config_import.html",
        {
            "project": project,
            "result": result,
            "preview": preview,
            "error": error,
        },
    )

def server_detail(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    server = get_object_or_404(
        ServerAsset,
        pk=pk,
        project=project,
        is_deleted=False,
    )

    return render(
        request,
        "projectManage_v2/server_detail.html",
        {"project": project, "server": server},
    )


def sn_list(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    stat_type = request.GET.get("type", "all")

    return JsonResponse(
        {
            "success": True,
            "data": get_sn_values(project, stat_type),
        }
    )


def server_config_template(request):
    """下载服务器配置导入模板（包含所有数量字段）"""
    wb = Workbook()
    ws = wb.active
    ws.title = "服务器配置模板"

    # 完整的表头，包含所有数量字段
    headers = [
        "服务器SN",
        "服务器型号",
        "供应商",
        "机柜",
        "机位",
        "BMC_IP",
        "GPU型号",
        "GPU数量",
        "GPU_SN",
        "CPU型号",
        "内存型号",
        "内存数量",
        "内存SN",
        "系统盘型号",
        "系统盘数量",
        "系统盘SN",
        "数据盘型号",
        "数据盘数量",
        "数据盘SN",
        "业务网卡型号",
        "业务网卡数量",
        "业务网卡SN",
        "存储网卡型号",
        "存储网卡数量",
        "存储网卡SN",
        "计算网卡型号",
        "计算网卡数量",
        "计算网卡SN",
        "备注",
    ]

    # 设置表头样式
    header_font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")

    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment

    # 设置列宽
    column_widths = {
        'A': 15,  # 服务器SN
        'B': 15,  # 服务器型号
        'C': 12,  # 供应商
        'D': 10,  # 机柜
        'E': 10,  # 机位
        'F': 15,  # BMC_IP
        'G': 15,  # GPU型号
        'H': 10,  # GPU数量
        'I': 20,  # GPU_SN
        'J': 20,  # CPU型号
        'K': 18,  # 内存型号
        'L': 10,  # 内存数量
        'M': 25,  # 内存SN
        'N': 18,  # 系统盘型号
        'O': 10,  # 系统盘数量
        'P': 25,  # 系统盘SN
        'Q': 18,  # 数据盘型号
        'R': 10,  # 数据盘数量
        'S': 25,  # 数据盘SN
        'T': 20,  # 业务网卡型号
        'U': 10,  # 业务网卡数量
        'V': 25,  # 业务网卡SN
        'W': 20,  # 存储网卡型号
        'X': 10,  # 存储网卡数量
        'Y': 25,  # 存储网卡SN
        'Z': 20,  # 计算网卡型号
        'AA': 10, # 计算网卡数量
        'AB': 25, # 计算网卡SN
        'AC': 30, # 备注
    }

    for col_letter, width in column_widths.items():
        ws.column_dimensions[col_letter].width = width

    # 设置表头行高
    ws.row_dimensions[1].height = 25

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="服务器配置模板.xlsx"'

    wb.save(response)
    return response


def server_config_export(request, project_pk):
    """导出项目的服务器配置信息为Excel（包含所有数量字段）"""
    project = get_object_or_404(Project, pk=project_pk, is_deleted=False)
    servers = project.servers.filter(is_deleted=False).order_by("sn")

    wb = Workbook()
    ws = wb.active
    ws.title = "服务器配置清单"

    # 调整后的表头，GPU信息放到CPU型号后面
    headers = [
        "SN",
        "供应商",
        "服务器型号",
        "机柜",
        "机位",
        "BMC IP",
        "CPU型号",
        "GPU型号",
        "GPU数量",
        "GPU SN",
        "内存型号",
        "内存数量",
        "内存SN",
        "系统盘型号",
        "系统盘数量",
        "系统盘SN",
        "数据盘型号",
        "数据盘数量",
        "数据盘SN",
        "业务网卡型号",
        "业务网卡数量",
        "业务网卡SN",
        "存储网卡型号",
        "存储网卡数量",
        "存储网卡SN",
        "计算网卡型号",
        "计算网卡数量",
        "计算网卡SN",
        "设备状态",
        "备注",
    ]

    # 样式定义
    header_font = Font(name="微软雅黑", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    cell_font = Font(name="微软雅黑", size=10)
    cell_alignment = Alignment(vertical="center", wrap_text=False)
    cell_alignment_wrap = Alignment(vertical="center", wrap_text=True)

    thin_border = Border(
        left=Side(style="thin", color="D1D5DB"),
        right=Side(style="thin", color="D1D5DB"),
        top=Side(style="thin", color="D1D5DB"),
        bottom=Side(style="thin", color="D1D5DB"),
    )

    # 表头行高
    ws.row_dimensions[1].height = 30

    # 写入表头
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # 写入数据
    for row_idx, server in enumerate(servers, 2):
        # 设备状态映射
        status_display = "正常" if server.status == ServerAsset.STATUS_NORMAL else "异常"

        # 调整后的数据顺序，GPU信息放到CPU型号后面
        row_data = [
            server.sn,
            server.supplier or "",
            server.server_model or "",
            server.rack or "",
            server.rack_position or "",
            server.bmc_ip or "",
            server.cpu_model or "",
            server.gpu_model or "",
            server.gpu_count if server.gpu_count is not None else "",
            server.gpu_sns or "",
            server.memory_model or "",
            server.memory_count if server.memory_count is not None else "",
            server.memory_sns or "",
            server.sys_disk_model or "",
            server.sys_disk_count if server.sys_disk_count is not None else "",
            server.sys_disk_sns or "",
            server.data_disk_model or "",
            server.data_disk_count if server.data_disk_count is not None else "",
            server.data_disk_sns or "",
            server.service_network_card_model or "",
            server.service_network_card_count if server.service_network_card_count is not None else "",
            server.service_network_card_sns or "",
            server.storage_network_card_model or "",
            server.storage_network_card_count if server.storage_network_card_count is not None else "",
            server.storage_network_card_sns or "",
            server.compute_network_card_model or "",
            server.compute_network_card_count if server.compute_network_card_count is not None else "",
            server.compute_network_card_sns or "",
            status_display,
            server.remark or "",
        ]

        ws.row_dimensions[row_idx].height = 22

        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = cell_font
            cell.border = thin_border

            # SN列使用等宽字体并加粗
            if col_idx == 1:
                cell.font = Font(name="Consolas", size=10, bold=True)
                cell.alignment = Alignment(vertical="center")
            # SN相关列使用换行（GPU SN、内存SN、系统盘SN、数据盘SN、网卡SN等）
            elif col_idx in [10, 13, 16, 19, 22, 25, 28]:
                cell.alignment = cell_alignment_wrap
            # 状态列居中
            elif col_idx == 29:
                cell.alignment = Alignment(horizontal="center", vertical="center")
                # 异常状态标红
                if value == "异常":
                    cell.font = Font(name="微软雅黑", size=10, bold=True, color="DC2626")
            else:
                cell.alignment = cell_alignment

    # 调整后的列宽设置
    column_widths = {
        1: 22,  # SN
        2: 12,  # 供应商
        3: 25,  # 服务器型号
        4: 10,  # 机柜
        5: 8,   # 机位
        6: 16,  # BMC IP
        7: 35,  # CPU型号
        8: 20,  # GPU型号
        9: 10,  # GPU数量
        10: 35, # GPU SN
        11: 25, # 内存型号
        12: 10, # 内存数量
        13: 35, # 内存SN
        14: 25, # 系统盘型号
        15: 10, # 系统盘数量
        16: 30, # 系统盘SN
        17: 25, # 数据盘型号
        18: 10, # 数据盘数量
        19: 30, # 数据盘SN
        20: 22, # 业务网卡型号
        21: 10, # 业务网卡数量
        22: 30, # 业务网卡SN
        23: 22, # 存储网卡型号
        24: 10, # 存储网卡数量
        25: 30, # 存储网卡SN
        26: 22, # 计算网卡型号
        27: 10, # 计算网卡数量
        28: 30, # 计算网卡SN
        29: 12, # 设备状态
        30: 30, # 备注
    }

    for col_idx, width in column_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # 冻结首行
    ws.freeze_panes = "A2"

    # 自动筛选
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(servers) + 1}"

    # 返回响应
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    # 文件名使用项目名，避免特殊字符
    safe_project_name = "".join(c for c in project.name if c.isalnum() or c in (' ', '-', '_')).strip()
    filename = f"{safe_project_name}_服务器配置清单.xlsx"
    response["Content-Disposition"] = f'attachment; filename="{filename.encode().decode("latin-1")}"'

    wb.save(response)
    return response


def asset_list(request):
    """资产管理页 - 展示所有项目的服务器全量信息"""
    projects = Project.objects.filter(is_deleted=False).order_by("name")
    selected_project_id = request.GET.get("project_id", "")

    # 默认选第一个项目
    if not selected_project_id and projects.exists():
        selected_project_id = str(projects.first().id)

    servers = (
        ServerAsset.objects
        .filter(is_deleted=False, project_id=selected_project_id)
        .select_related("project")
        .order_by("sn")
    ) if selected_project_id else ServerAsset.objects.none()

    # 确保 selected_project_id 正确传递
    context = {
        "servers": servers,
        "projects": projects,
        "selected_project_id": selected_project_id,
    }

    return render(request, "projectManage_v2/server_asset_list.html", context)
@login_required
@csrf_exempt
def save_checkbox_state(request):
    """保存复选框状态到服务器"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})

    try:
        data = json.loads(request.body)
        project_id = data.get('project_id')
        checkbox_states = data.get('states', {})

        if not project_id:
            return JsonResponse({'success': False, 'error': 'project_id required'})

        # 获取项目对象
        try:
            project = Project.objects.get(id=project_id, is_deleted=False)
        except Project.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Project not found'})

        # 保存或更新偏好
        preference, created = UserPreference.objects.update_or_create(
            user=request.user,
            project=project,
            preference_key='checkbox_states',
            defaults={'preference_value': json.dumps(checkbox_states)}
        )

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def load_checkbox_state(request, project_id):
    """从服务器加载复选框状态"""
    try:
        project = Project.objects.get(id=project_id, is_deleted=False)

        try:
            preference = UserPreference.objects.get(
                user=request.user,
                project=project,
                preference_key='checkbox_states'
            )
            return JsonResponse({
                'success': True,
                'states': json.loads(preference.preference_value)
            })
        except UserPreference.DoesNotExist:
            return JsonResponse({'success': True, 'states': None})
    except Project.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Project not found'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@csrf_exempt
def update_server_sn(request, server_id):
    """更新服务器的SN字段"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Method not allowed'})

    try:
        data = json.loads(request.body)
        field_name = data.get('field')
        value = data.get('value')
        green_status = data.get('green_status', False)

        server = ServerAsset.objects.get(id=server_id, is_deleted=False)

        # # 检查权限
        # if not can_modify_project(request.user, server.project):
        #     return JsonResponse({'success': False, 'error': '无权限修改'})

        # 更新SN字段
        setattr(server, field_name, value)

        # 更新绿色状态字段
        green_field_name = field_name + '_green'
        setattr(server, green_field_name, green_status)

        server.save()

        return JsonResponse({'success': True})
    except ServerAsset.DoesNotExist:
        return JsonResponse({'success': False, 'error': '服务器不存在'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def sn_reverse_lookup(request):
    grouped_results = []
    unmatched_list = []
    input_text = ""

    if request.method == "POST":
        input_text = request.POST.get("sn_list", "").strip()

        if input_text:
            normalized = input_text
            normalized = re.sub(r'[，,、;；:：!！?？。\.\r\n\t\[\]【】\(\)（）《》""''…—\\/|]', ' ', normalized)

            sn_list = []
            seen = set()
            for word in normalized.split():
                sn = word.strip().strip('"').strip("'")
                if sn and sn not in seen:
                    sn_list.append(sn)
                    seen.add(sn)

            servers = ServerAsset.objects.filter(
                is_deleted=False,
                project__is_deleted=False
            ).select_related("project")

            sn_fields = [
                ("gpu_sns", "GPU"),
                ("memory_sns", "内存"),
                ("sys_disk_sns", "系统盘"),
                ("data_disk_sns", "数据盘"),
                ("service_network_card_sns", "业务网卡"),
                ("storage_network_card_sns", "存储网卡"),
                ("compute_network_card_sns", "计算网卡"),
            ]

            for search_sn in sn_list:
                found_any = False
                for server in servers:
                    for field_name, label in sn_fields:
                        value = getattr(server, field_name, None)
                        if value:
                            sns = [s.strip() for s in value.split() if s.strip()]
                            if search_sn in sns:
                                existing = None
                                for g in grouped_results:
                                    if g["server_id"] == server.id:
                                        existing = g
                                        break
                                if existing:
                                    existing["parts"].append({
                                        "sn": search_sn,
                                        "type": label,
                                    })
                                    existing["count"] = len(existing["parts"])
                                else:
                                    grouped_results.append({
                                        "server_sn": server.sn,
                                        "server_id": server.id,
                                        "project_id": server.project.id,
                                        "project_name": server.project.name,
                                        "parts": [{"sn": search_sn, "type": label}],
                                        "count": 1,
                                    })
                                found_any = True

                if not found_any:
                    unmatched_list.append(search_sn)

    total_input = len(set(
        w.strip().strip('"').strip("'")
        for w in re.sub(r'[，,、;；:：!！?？。\.\r\n\t\[\]【】\(\)（）《》""''…—\\/|]', ' ', input_text).split()
        if w.strip()
    )) if input_text else 0

    return render(request, "projectManage_v2/sn_reverse_lookup.html", {
        "input_text": input_text,
        "grouped_results": grouped_results,
        "unmatched_list": unmatched_list,
        "total_input": total_input,
        "matched_count": sum(g["count"] for g in grouped_results),
        "unmatched_count": len(unmatched_list),
    })
