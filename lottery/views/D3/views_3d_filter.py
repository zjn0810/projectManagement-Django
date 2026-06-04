from django.http import HttpResponse
from django.shortcuts import render
from lottery.models import TimesIn3DHistory
from django.db.models import F, Func, Max, Q


class Greatest(Func):
    function = 'GREATEST'


class Least(Func):
    function = 'LEAST'


def hello(request):
    return render(request, 'lottory/D3/hello.html')


def combinations(request):
    if request.method == "POST":
        sha_hao = request.POST.getlist('sha_hao')
        ding_dan = request.POST.getlist('ding_dan')
        sha_he_zhi = request.POST.getlist('sha_he_zhi')
        ding_he_zhi = request.POST.getlist('ding_he_zhi')
        sha_hundred = request.POST.getlist('bai_wei_sha_hao')
        sha_tens = request.POST.getlist('shi_wei_sha_hao')
        sha_ones = request.POST.getlist('ge_wei_sha_hao')
        ding_hundred = request.POST.getlist('bai_wei_ding_dan')
        ding_tens = request.POST.getlist('shi_wei_ding_dan')
        ding_ones = request.POST.getlist('ge_wei_ding_dan')
        sha_kd = request.POST.getlist('sha_kuadu')
        ding_kd = request.POST.getlist('ding_kuadu')
        sha_frequency = request.POST.getlist('sha_frequence')
        sha_tolast = request.POST.getlist('sha_tolastissue')
        ding_zu = request.POST.getlist('ding_zu')

        combinations = TimesIn3DHistory.objects.all()

        if sha_hao:
            combinations = combinations.exclude(hundred__in=sha_hao).exclude(tens__in=sha_hao).exclude(ones__in=sha_hao)

        if ding_dan:
            combinations = combinations.filter(hundred__in=ding_dan) | combinations.filter(
                tens__in=ding_dan) | combinations.filter(ones__in=ding_dan)

        if sha_hundred:
            combinations = combinations.exclude(hundred__in=sha_hundred)

        if sha_tens:
            combinations = combinations.exclude(tens__in=sha_tens)

        if sha_ones:
            combinations = combinations.exclude(ones__in=sha_ones)

        if ding_hundred:
            combinations = combinations.filter(hundred__in=ding_hundred)

        if ding_tens:
            combinations = combinations.filter(tens__in=ding_tens)

        if ding_ones:
            combinations = combinations.filter(ones__in=ding_ones)

        if sha_kd:
            for shkd in sha_kd:
                shkd = int(shkd)
                combinations = combinations.annotate(
                    max_digit=Greatest('hundred', 'tens', 'ones'),
                    min_digit=Least('hundred', 'tens', 'ones')
                )
                combinations = combinations.annotate(
                    span=F('max_digit') - F('min_digit')
                ).exclude(span=shkd)

        if ding_kd:
            ding_kd = [int(dingkd) for dingkd in ding_kd]
            combinations = combinations.annotate(
                max_digit=Greatest('hundred', 'tens', 'ones'),
                min_digit=Least('hundred', 'tens', 'ones')
            )
            combinations = combinations.annotate(
                span=F('max_digit') - F('min_digit')
            ).filter(span__in=ding_kd)

        if sha_he_zhi:
            for shhz in sha_he_zhi:
                combinations = combinations.annotate(total=F('hundred') + F('tens') + F('ones')).exclude(total=int(shhz))

        if ding_he_zhi:
            ding_he_zhi = [int(dhz) for dhz in ding_he_zhi]
            combinations = combinations.annotate(total=F('hundred') + F('tens') + F('ones')).filter(total__in=ding_he_zhi)

        if sha_frequency:
            sha_frequency = [int(freq) for freq in sha_frequency]
            combinations = combinations.exclude(frequency__in=sha_frequency)

        if sha_tolast:
            for value in sha_tolast:
                if value == '0.1':
                    combinations = combinations.exclude(tolast_gap__range=(0, 100))
                elif value == '0.5':
                    combinations = combinations.exclude(tolast_gap__range=(0, 500))
                else:
                    tolast_value = int(value)
                    range_start = (tolast_value - 1) * 1000
                    range_end = tolast_value * 1000
                    combinations = combinations.exclude(tolast_gap__range=(range_start, range_end))

        if ding_zu:
            for value in ding_zu:
                ding_zu_value = int(value)
                if ding_zu_value == 3:
                    combinations = combinations.filter(
                        Q(hundred=F('tens')) | Q(hundred=F('ones')) | Q(tens=F('ones')) |
                        (Q(hundred=F('tens')) & Q(tens=F('ones')))
                    )
                elif ding_zu_value == 6:
                    combinations = combinations.exclude(
                        Q(hundred=F('tens')) | Q(hundred=F('ones')) | Q(tens=F('ones'))
                    )
        combinations = [f"{comb.hundred}{comb.tens}{comb.ones}" for comb in combinations]

        max_frequency = TimesIn3DHistory.objects.aggregate(Max('frequency'))['frequency__max']


        return render(request, 'D3/fucai3d_filter.html', {
            'combinations': combinations,
            'numbers': range(10),
            'sums': range(28),
            'max_frequency': range(1, max_frequency+1),
        })

    else:
        combinations = TimesIn3DHistory.objects.all()
        combinations = [f"{comb.hundred}{comb.tens}{comb.ones}" for comb in combinations]
        max_frequency = TimesIn3DHistory.objects.aggregate(Max('frequency'))['frequency__max']


        return render(request, 'D3/fucai3d_filter.html', {
            'combinations': combinations,
            'numbers': range(10),
            'sums': range(28),
            'max_frequency': range(1, max_frequency+1),
        })
