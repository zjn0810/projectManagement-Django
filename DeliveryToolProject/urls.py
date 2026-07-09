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
from DeliveryTool.views.love_ppt import love_ppt
from DeliveryTool.views.love_tree import love_tree
from DeliveryTool.views.ip_lookup import ip_lookup
from DeliveryTool.views.ip_monitor import ip_monitor
from DeliveryTool.views.tools import tools
from DeliveryTool.views.pcie_io import pcie_io
from DeliveryTool.views import fix, home


urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', user_login),
    path('fix/', fix.fix),

    path("", home.root_redirect),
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
    path("portfolio/", include("portfolio.urls")),

]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
