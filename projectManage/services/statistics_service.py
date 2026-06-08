from django.db.models import Count, Q
import json
from django.shortcuts import render
from django.core.serializers.json import DjangoJSONEncoder
from projectManage.models import Project, ServerAsset, RepairRecord

class ProjectStatsService:
    def __init__(self, project_id):
        self.project_id = project_id
        self.project = Project.objects.get(pk=project_id, is_deleted=False)

    def server_repair_counts(self):
        servers = self.project.servers.filter(
            is_deleted=False
        ).annotate(
            repair_count=Count(
                "repair_records",
                filter=Q(repair_records__is_deleted=False)
            )
        ).order_by("-repair_count")

        return [
            {
                "sn": s.sn,
                "supplier": s.supplier,
                "repair_count": s.repair_count,
            }
            for s in servers
        ]



def get_project_fault_rate_optimized():
    """
    🚀 高性能版本：
    - 避免 JOIN repair_records
    - 减少 DISTINCT
    - 拆分两次聚合
    """

    projects = Project.objects.filter(is_deleted=False).order_by("name")

    # 1️⃣ 服务器总数
    total_map = dict(
        projects.annotate(
            total=Count("servers", filter=Q(servers__is_deleted=False))
        ).values_list("id", "total")
    )

    # 2️⃣ 故障服务器数
    fault_map = dict(
        projects.annotate(
            fault=Count(
                "servers",
                filter=Q(
                    servers__is_deleted=False,
                    servers__repair_records__is_deleted=False,
                ),
            )
        ).values_list("id", "fault")
    )

    result = []

    for p in projects:
        total = total_map.get(p.id, 0)
        fault = fault_map.get(p.id, 0)

        rate = round(fault * 100 / total, 2) if total else 0

        result.append({
            "id": p.id,
            "name": p.name,
            "total_servers": total,
            "fault_servers": fault,
            "fault_rate": rate,
        })

    return result

def get_project_fault_rate():
    projects = (
        Project.objects.filter(is_deleted=False)
        .annotate(
            total_servers=Count(
                "servers",
                filter=Q(servers__is_deleted=False),
                distinct=True,
            ),
            fault_servers=Count(
                "servers",
                filter=Q(
                    servers__is_deleted=False,
                    servers__repair_records__is_deleted=False,
                ),
                distinct=True,
            ),
        )
        .order_by("name")
    )

    result = []

    for p in projects:
        rate = round(p.fault_servers * 100 / p.total_servers, 2) if p.total_servers else 0

        result.append({
            "id": p.id,
            "name": p.name,
            "total_servers": p.total_servers,
            "fault_servers": p.fault_servers,
            "fault_rate": rate,
        })

    return result




from django.db.models import Count, Q
from projectManage.models import Project, ServerAsset, RepairRecord


# =========================
# ✔ 供应商标准化函数
# =========================
def normalize_supplier(name):
    if not name:
        return "UNKNOWN"

    name = name.strip().lower()

    mapping = {
        "dell": "Dell",
        "dell inc": "Dell",
        "dell服务器": "Dell",

        "hp": "HP",
        "hewlett-packard": "HP",
        "hp inc": "HP",

        "lenovo": "Lenovo",
        "联想": "Lenovo",
    }

    return mapping.get(name, name.title())


def get_dashboard_data():

    projects = Project.objects.filter(is_deleted=False)

    result = []

    # =========================
    # repair tickets（按项目聚合）
    # =========================
    repair_map = dict(
        RepairRecord.objects
        .filter(is_deleted=False, server__project_id__isnull=False)
        .values("server__project_id")
        .annotate(cnt=Count("id"))
        .values_list("server__project_id", "cnt")
    )

    for p in projects:

        servers = ServerAsset.objects.filter(
            project=p,
            is_deleted=False
        )

        total_servers = servers.count()

        fault_servers = servers.filter(
            repair_records__is_deleted=False
        ).distinct().count()

        repair_tickets = repair_map.get(p.id, 0)

        fault_rate = round(
            fault_servers * 100 / total_servers, 2
        ) if total_servers else 0

        # =========================
        # ✔ 供应商统计（已标准化）
        # =========================
        supplier_stats = {}

        for s in servers:
            sup = normalize_supplier(s.supplier)

            if sup not in supplier_stats:
                supplier_stats[sup] = {
                    "total": 0,
                    "fault": 0
                }

            supplier_stats[sup]["total"] += 1

            if s.repair_records.filter(is_deleted=False).exists():
                supplier_stats[sup]["fault"] += 1

        suppliers = {}

        for k, v in supplier_stats.items():
            suppliers[k] = round(
                v["fault"] * 100 / v["total"], 2
            ) if v["total"] else 0

        result.append({
            "id": p.id,
            "name": p.name,

            # ================= KPI =================
            "total_servers": total_servers,
            "fault_servers": fault_servers,
            "repair_tickets": repair_tickets,
            "fault_rate": fault_rate,

            # ================= supplier =================
            "suppliers": suppliers
        })

    return result

def get_supplier_fault_rate_by_project():

    data = {}

    qs = (
        ServerAsset.objects
        .filter(is_deleted=False)
        .values("project__name", "supplier")
        .annotate(
            total=Count("id"),
            fault=Count(
                "repair_records",
                filter=Q(repair_records__is_deleted=False),
                distinct=True
            )
        )
    )

    for row in qs:
        project = row["project__name"]
        supplier = row["supplier"]

        if project not in data:
            data[project] = []

        rate = round((row["fault"] / row["total"]) * 100, 2) if row["total"] else 0

        data[project].append({
            "supplier": supplier,
            "rate": rate
        })

    return data
