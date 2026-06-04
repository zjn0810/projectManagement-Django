"""
URL configuration for DeliveryToolProject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from accounts.views import user_login
from DeliveryTool.views.home import home
from DeliveryTool.views.love_ppt import love_ppt
from DeliveryTool.views.love_tree import love_tree
from DeliveryTool.views.ip_lookup import ip_lookup
from DeliveryTool.views.ip_monitor import ip_monitor
from DeliveryTool.views.tools import tools
from DeliveryTool.views.pcie_io import pcie_io
from dashboard.views.projectManage import views as project_views
from dashboard.views.serverManage import import_sn_supplier, import_config, device_detail, repair_list, project_server_func
from dashboard.views.repairManage import repair_add

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', user_login),
    path("dashboard/", project_views.dashboard, name="dashboard"),

    # 项目管理
    path("project/list/", project_views.project_list, name="project_list"),
    path("project/add/", project_views.project_add, name="project_add"),
    path("project/edit/<int:pk>/", project_views.project_edit, name="project_edit"),
    path("project/delete/<int:pk>/", project_views.project_delete, name="project_delete"),

    # 服务器信息管理
    path("project/func/",project_server_func.project_server_func),
    path('server/import/', import_sn_supplier.import_sn_supplier),
    path('server/config/import/', import_config.import_config),
    path('server/detail/', device_detail.device_detail),
    path('server/repair/', repair_list.repair_list),

    # 维修管理
    path("repair/list/", repair_add.repair_list),

    path("repair/add/", repair_add.repair_add),
    path("repair/edit/<int:pk>/", repair_add.repair_edit),
    path("repair/delete/<int:pk>/", repair_add.repair_delete),

    path("repair/sn/search/", repair_add.sn_search),

    path("repair/sync-status/", repair_add.sync_all_sn_status),
    path("repair/delete/<int:pk>/", repair_add.repair_delete),

    path(
        "server/func/",
        project_server_func.project_server_func,
        name="project_server_func"
    ),

    path(
        "server/sn/list/",
        project_server_func.get_sn_list,
        name="get_sn_list"
    ),

    path("", home, name="home"),
    path("玲玲/", love_ppt, name="love_ppt"),
    path("tree/", love_tree, name="love_tree"),
    path("ip/", ip_lookup, name="ip_lookup"),
    path("ip-monitor/", ip_monitor, name="ip_monitor"),
    path("tools/", tools, name="tools"),
    path("pcie-io/", pcie_io, name="pcie_io"),
    path("excel-analyzer/", include("excel_analyzer.urls")),
    path("lottery/", include("lottery.urls")),
    path("logtool/", include("logtool.urls")),
    path("pm/", include("projectManage.urls")),

]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
