from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone

from dashboard.models import (
    ServerRepairRecord,
    suanlixiaozhen_device_sn_supplier_status
)


# 工单列表
def repair_list(request):

    data = ServerRepairRecord.objects.all().order_by("-id")

    return render(
        request,
        "serverManage/repair_list.html",
        {"data": data}
    )


# 新增工单
def repair_add(request):

    error = None

    if request.method == "POST":

        try:

            obj = ServerRepairRecord()

            obj.server_sn = request.POST.get("server_sn")
            obj.server_vendor = request.POST.get("server_vendor")

            obj.report_time = request.POST.get("report_time")

            obj.is_completed = request.POST.get("is_completed", 0)

            obj.repair_finish_time = (
                request.POST.get("repair_finish_time") or None
            )

            obj.fault_description = request.POST.get(
                "fault_description"
            )

            obj.fault_reason = request.POST.get(
                "fault_reason"
            )

            obj.is_return_factory = request.POST.get(
                "is_return_factory", 0
            )

            obj.return_factory_time = (
                request.POST.get("return_factory_time") or None
            )

            obj.return_time = (
                request.POST.get("return_time") or None
            )

            obj.return_status = request.POST.get(
                "return_status", 0
            )

            obj.repair_method = request.POST.get(
                "repair_method"
            )

            obj.fault_screenshot = request.POST.get(
                "fault_screenshot"
            )

            obj.fault_log_path = request.POST.get(
                "fault_log_path"
            )

            obj.repair_entity = request.POST.get(
                "repair_entity"
            )

            obj.remark = request.POST.get(
                "remark"
            )

            obj.save()

            return redirect("/repair/list/")

        except Exception as e:

            error = str(e)

    return render(
        request,
        "serverManage/repair_add.html",
        {"error": error}
    )


# 编辑工单
def repair_edit(request, pk):

    obj = get_object_or_404(
        ServerRepairRecord,
        id=pk
    )

    if request.method == "POST":

        obj.server_sn = request.POST.get("server_sn")
        obj.server_vendor = request.POST.get("server_vendor")

        obj.report_time = request.POST.get("report_time")

        obj.is_completed = request.POST.get(
            "is_completed", 0
        )

        obj.repair_finish_time = (
            request.POST.get("repair_finish_time") or None
        )

        obj.fault_description = request.POST.get(
            "fault_description"
        )

        obj.fault_reason = request.POST.get(
            "fault_reason"
        )

        obj.is_return_factory = request.POST.get(
            "is_return_factory", 0
        )

        obj.return_factory_time = (
            request.POST.get("return_factory_time") or None
        )

        obj.return_time = (
            request.POST.get("return_time") or None
        )

        obj.return_status = request.POST.get(
            "return_status", 0
        )

        obj.repair_method = request.POST.get(
            "repair_method"
        )

        obj.fault_screenshot = request.POST.get(
            "fault_screenshot"
        )

        obj.fault_log_path = request.POST.get(
            "fault_log_path"
        )

        obj.repair_entity = request.POST.get(
            "repair_entity"
        )

        obj.remark = request.POST.get(
            "remark"
        )

        obj.save()

        return redirect("/repair/list/")

    return render(
        request,
        "repair_manage/list_edit.html",
        {"obj": obj}
    )


# 删除工单
def repair_delete(request, pk):

    obj = get_object_or_404(
        ServerRepairRecord,
        id=pk
    )

    obj.delete()

    return redirect("/repair/list/")


# SN搜索
def sn_search(request):

    keyword = request.GET.get("keyword", "")

    data = (
        suanlixiaozhen_device_sn_supplier_status.objects
        .filter(sn__icontains=keyword)
        .values("sn", "supplier")[:10]
    )

    return JsonResponse(
        list(data),
        safe=False
    )
