from django.shortcuts import render
from django.http import JsonResponse
from lottery.models import D3AllZuComb

def get_sleep_data(request):
    """返回指定期数范围内的sleep字段数据"""
    try:
        period = request.GET.get('period', 100)

        if period == 'all':
            data = D3AllZuComb.objects.values('issue', 'sleep').order_by('issue')  # 按期号排序
        else:
            period = int(period)
            data = D3AllZuComb.objects.order_by('-issue')[:period].values('issue', 'sleep')

        data = sorted(list(data), key=lambda x: x['issue'])  # 确保最终数据按期号排序

        return JsonResponse({'data': data})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def sleep_chart_view(request):
    """渲染 Sleep 字段折线走势图页面"""
    return render(request, 'D3/D3zuTrend.html')
