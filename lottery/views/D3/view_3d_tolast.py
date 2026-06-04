from django.shortcuts import render
from django.http import JsonResponse
from lottery.models import Fucai3dHistory, TimesIn3DHistory, Every3dIssueToLast


#@login_required
def tolast(request):
    # 定义百、十、个位数字的范围
    number_range = range(10)
    # 初始化查询结果变量
    result = None

    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        # 获取POST请求中的百、十、个位数字
        hundred = request.POST.get('hundred')
        tens = request.POST.get('tens')
        ones = request.POST.get('ones')

        if hundred and tens and ones:
            # 拼接成完整的号码字符串
            number = f"{hundred}{tens}{ones}"
            # 计算符合条件的记录数量
            latest_draw = Fucai3dHistory.objects.latest('id')
            latest_id = latest_draw.id
            count = TimesIn3DHistory.objects.get(hundred=hundred, tens=tens, ones=ones).frequency
            last_date = TimesIn3DHistory.objects.get(hundred=hundred, tens=tens, ones=ones).last_time
            last_issue = TimesIn3DHistory.objects.get(hundred=hundred, tens=tens, ones=ones).last_issue
            gap = TimesIn3DHistory.objects.get(hundred=hundred, tens=tens, ones=ones).tolast_gap
            # 设置查询结果
            result = {
                'all': latest_id,
                'number': number,
                'count': count,
                'last_date': last_date,
                'issue': last_issue,
                'gap': gap
            }
            return JsonResponse({'result': result})
        else:
            return JsonResponse({'result': None})

    # 获取最近的1000条开奖记录
    recent_draws = Fucai3dHistory.objects.all().order_by('-issue_no')[:1000]
    draw_data = []
    # 遍历最近的开奖记录
    for draw in recent_draws:
        # 计算当前号码组合出现的次数
        occurrence_count = TimesIn3DHistory.objects.get(hundred=draw.first_digit, tens=draw.second_digit, ones=draw.third_digit).frequency
        # 获取当前号码组合的上一次出现记录
        gap = Every3dIssueToLast.objects.get(issue=draw.issue_no).same_to_last
        # 将计算结果添加到开奖记录列表中
        draw_data.append({
            'date': draw.open_date,
            'issue': draw.issue_no,
            'number': f"{draw.first_digit}{draw.second_digit}{draw.third_digit}",
            'count': occurrence_count,
            'gap': gap
        })

    # 渲染模板并传递数据
    return render(request, 'D3/3D_tolast.html', {
        'result': result,    # 查询结果
        'draw_data': draw_data,  # 最近50期的开奖记录
        'number_range': number_range  # 百、十、个位数字的范围
    })
