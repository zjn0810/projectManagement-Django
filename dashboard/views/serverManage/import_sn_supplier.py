import os
import pandas as pd
from django.shortcuts import render
from django.conf import settings
from dashboard.models import suanlixiaozhen_device_sn_supplier_status


def import_sn_supplier(request):

    if request.method == 'GET':
        return render(request, 'serverManage/import_sn_supplier.html')

    file = request.FILES.get('file')

    if not file:
        return render(request, 'serverManage/import_sn_supplier.html', {
            "error": "未选择文件"
        })

    # 临时保存文件
    upload_path = os.path.join(settings.MEDIA_ROOT, file.name)

    with open(upload_path, 'wb+') as f:
        for chunk in file.chunks():
            f.write(chunk)

    try:
        df = pd.read_excel(upload_path)

        # ===== 1. 校验字段 =====
        required_cols = {"服务器SN", "供应商"}

        if not required_cols.issubset(df.columns):
            os.remove(upload_path)
            return render(request, 'serverManage/import_sn_supplier.html', {
                "error": f"Excel缺少必要列：{required_cols - set(df.columns)}"
            })

        # ===== 2. 数据写入 =====
        devices = []

        for _, row in df.iterrows():

            sn = str(row["服务器SN"]).strip()
            supplier = str(row["供应商"]).strip()

            if not sn:
                continue

            devices.append(
                suanlixiaozhen_device_sn_supplier_status(
                    sn=sn,
                    supplier=supplier,
                    status=1
                )
            )

        suanlixiaozhen_device_sn_supplier_status.objects.bulk_create(devices)

        # ===== 3. 删除文件 =====
        os.remove(upload_path)

        return render(request, 'serverManage/import_sn_supplier.html', {
            "msg": "导入成功"
        })

    except Exception as e:

        # 删除文件
        if os.path.exists(upload_path):
            os.remove(upload_path)

        return render(request, 'serverManage/import_sn_supplier.html', {
            "error": f"导入失败：{str(e)}"
        })
