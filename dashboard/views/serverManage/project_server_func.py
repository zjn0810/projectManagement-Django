from django.shortcuts import render
from django.http import JsonResponse

from dashboard.models import (
    suanlixiaozhen_device_sn_supplier_status,
    ServerRepairRecord
)


def project_server_func(request):

    total_count = (
        suanlixiaozhen_device_sn_supplier_status.objects.count()
    )

    normal_count = (
        suanlixiaozhen_device_sn_supplier_status.objects
        .filter(status=1)
        .count()
    )

    abnormal_count = (
        suanlixiaozhen_device_sn_supplier_status.objects
        .filter(status=0)
        .count()
    )

    repairing_count = (
        ServerRepairRecord.objects
        .filter(return_status=True)
        .count()
    )

    pending_count = (
        ServerRepairRecord.objects
        .filter(return_status=False)
        .count()
    )

    context = {
        "total_count": total_count,
        "normal_count": normal_count,
        "abnormal_count": abnormal_count,
        "repairing_count": repairing_count,
        "pending_count": pending_count,
    }

    return render(
        request,
        "serverManage/project_server_func.html",
        context
    )


def get_sn_list(request):

    stat_type = request.GET.get("type")

    sn_list = []

    if stat_type == "all":

        sn_list = list(
            suanlixiaozhen_device_sn_supplier_status.objects
            .values_list("sn", flat=True)
            .order_by("sn")
        )

    elif stat_type == "normal":

        sn_list = list(
            suanlixiaozhen_device_sn_supplier_status.objects
            .filter(status=1)
            .values_list("sn", flat=True)
            .order_by("sn")
        )

    elif stat_type == "abnormal":

        sn_list = list(
            suanlixiaozhen_device_sn_supplier_status.objects
            .filter(status=0)
            .values_list("sn", flat=True)
            .order_by("sn")
        )

    elif stat_type == "repairing":

        sn_list = list(
            ServerRepairRecord.objects
            .filter(return_status=True)
            .values_list("server_sn", flat=True)
            .distinct()
        )

    elif stat_type == "pending":

        sn_list = list(
            ServerRepairRecord.objects
            .filter(return_status=False)
            .values_list("server_sn", flat=True)
            .distinct()
        )

    return JsonResponse({
        "success": True,
        "data": sn_list
    })
