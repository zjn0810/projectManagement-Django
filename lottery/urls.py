from django.urls import path

from .views.index import index
from .views.D3.views_3d_filter import combinations
from .views.D3.view_3d_tolast import tolast
from .views.D3.D3zuTrend import get_sleep_data, sleep_chart_view
app_name = "lottery"

urlpatterns = [
    path("", index, name="index"),
    path("fucai3d_filter/",combinations,name="fucai3d_filter"),
    path("3d_tolast/",tolast, name="3d_tolast"),
    path('D3sleep-chart/', sleep_chart_view, name='D3sleep_chart'),

    path("D3zuTrend/",get_sleep_data,name="D3zuTrend"),
]
