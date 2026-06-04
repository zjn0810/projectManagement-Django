from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
import os

from django.conf import settings
from django.core.files.storage import FileSystemStorage

from dashboard.models import (
    ServerRepairRecord,
    suanlixiaozhen_device_sn_supplier_status
)


# =========================
# 统一同步SN状态函数
# =========================
def sync_sn_status(sn, is_completed):
    suanlixiaozhen_device_sn_supplier_status.objects.filter(
        sn=sn
    ).update(
        status=1 if is_completed else 0
    )


# =========================
# 列表
# =========================
def repair_list(request):
    data = ServerRepairRecord.objects.all().order_by("-id")

    return render(request, "repair_manage/repair_list.html", {
        "data": data
    })


# =========================
# 新增
# =========================
def repair_add(request):

    error = None

    if request.method == "POST":

        try:
            obj = ServerRepairRecord()

            obj.server_sn = request.POST.get("server_sn")
            obj.server_vendor = request.POST.get("server_vendor")

            report_time = request.POST.get("report_time")
            if not report_time:
                raise Exception("报修时间不能为空")

            obj.report_time = report_time
            obj.repair_finish_time = request.POST.get("repair_finish_time") or None

            # ===== 关键修复：bool转换 =====
            obj.is_completed = request.POST.get("is_completed") == "1"
            obj.is_return_factory = request.POST.get("is_return_factory") == "1"

            obj.return_factory_time = request.POST.get("return_factory_time") or None
            obj.return_time = request.POST.get("return_time") or None

            obj.fault_description = request.POST.get("fault_description")
            obj.fault_reason = request.POST.get("fault_reason")
            obj.repair_method = request.POST.get("repair_method")
            obj.repair_entity = request.POST.get("repair_entity")
            obj.remark = request.POST.get("remark")

            obj.return_status = request.POST.get("return_status") == "1"

            # ===== 文件：截图 =====
            screenshot = request.FILES.get("fault_screenshot")
            if screenshot:
                fs = FileSystemStorage(
                    location=os.path.join(settings.MEDIA_ROOT, "repair_screenshot")
                )
                filename = fs.save(screenshot.name, screenshot)
                obj.fault_screenshot = "/media/repair_screenshot/" + filename

            # ===== 文件：日志 =====
            log_file = request.FILES.get("fault_log_file")
            if log_file:
                fs = FileSystemStorage(
                    location=os.path.join(settings.MEDIA_ROOT, "repair_log")
                )
                filename = fs.save(log_file.name, log_file)
                obj.fault_log_path = "/media/repair_log/" + filename

            obj.save()

            # ===== 同步SN状态 =====
            sync_sn_status(obj.server_sn, obj.is_completed)

            return redirect("/repair/list/")

        except Exception as e:
            error = str(e)

    return render(request, "repair_manage/repair_add.html", {
        "error": error
    })


# =========================
# 编辑
# =========================
def repair_edit(request, pk):

    obj = get_object_or_404(ServerRepairRecord, id=pk)

    if request.method == "POST":

        obj.server_sn = request.POST.get("server_sn")
        obj.server_vendor = request.POST.get("server_vendor")

        obj.report_time = request.POST.get("report_time") or None
        obj.repair_finish_time = request.POST.get("repair_finish_time") or None

        # ===== 关键修复：bool转换 =====
        obj.is_completed = request.POST.get("is_completed") == "1"
        obj.is_return_factory = request.POST.get("is_return_factory") == "1"

        obj.return_factory_time = request.POST.get("return_factory_time") or None
        obj.return_time = request.POST.get("return_time") or None

        obj.fault_description = request.POST.get("fault_description")
        obj.fault_reason = request.POST.get("fault_reason")
        obj.repair_method = request.POST.get("repair_method")
        obj.repair_entity = request.POST.get("repair_entity")
        obj.remark = request.POST.get("remark")

        obj.return_status = request.POST.get("return_status") == "1"

        # ===== 文件：截图 =====
        screenshot = request.FILES.get("fault_screenshot")
        if screenshot:
            fs = FileSystemStorage(
                location=os.path.join(settings.MEDIA_ROOT, "repair_screenshot")
            )
            filename = fs.save(screenshot.name, screenshot)
            obj.fault_screenshot = "/media/repair_screenshot/" + filename

        # ===== 文件：日志 =====
        log_file = request.FILES.get("fault_log_file")
        if log_file:
            fs = FileSystemStorage(
                location=os.path.join(settings.MEDIA_ROOT, "repair_log")
            )
            filename = fs.save(log_file.name, log_file)
            obj.fault_log_path = "/media/repair_log/" + filename

        obj.save()

        # ===== 同步SN状态 =====
        sync_sn_status(obj.server_sn, obj.is_completed)

        return redirect("/repair/list/")

    return render(request, "repair_manage/list_edit.html", {
        "obj": obj
    })


# =========================
# 删除
# =========================
def repair_delete(request, pk):

    obj = get_object_or_404(ServerRepairRecord, id=pk)

    sn = obj.server_sn

    obj.delete()

    # 删除后统一置为 1
    suanlixiaozhen_device_sn_supplier_status.objects.filter(
        sn=sn
    ).update(
        status=1
    )

    return redirect("/repair/list/")


# =========================
# SN搜索
# =========================
def sn_search(request):

    keyword = request.GET.get("keyword", "")

    data = (
        suanlixiaozhen_device_sn_supplier_status.objects
        .filter(sn__icontains=keyword)
        .values("sn", "supplier")[:10]
    )

    return JsonResponse(list(data), safe=False)


def sync_all_sn_status(request):

    # 1. 取所有SN的最新维修状态
    sn_list = ServerRepairRecord.objects.values("server_sn").distinct()

    for item in sn_list:
        sn = item["server_sn"]

        # 2. 查询该SN是否存在“未完成维修”
        has_unfinished = ServerRepairRecord.objects.filter(
            server_sn=sn,
            is_completed=False
        ).exists()

        # 3. 同步状态
        suanlixiaozhen_device_sn_supplier_status.objects.filter(
            sn=sn
        ).update(
            status=0 if has_unfinished else 1
        )

    return redirect("/repair/list/")
