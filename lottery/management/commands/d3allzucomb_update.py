from django.core.management.base import BaseCommand
from itertools import combinations_with_replacement

from lottery.models import Fucai3dHistory, D3AllZuComb


class Command(BaseCommand):
    help = "D3AllZuComb 每日增量更新（只处理最新一期）"

    def handle(self, *args, **kwargs):

        # 生成所有组合
        all_combs = [
            ''.join(map(str, c))
            for c in combinations_with_replacement(range(10), 3)
        ]

        # 取最新一期
        latest = (
            Fucai3dHistory.objects
            .order_by('-id')
            .first()
        )

        if not latest:
            self.stdout.write("无数据")
            return

        # 已处理则跳过
        if D3AllZuComb.objects.filter(issue=latest.issue_no).exists():
            self.stdout.write("已更新过最新一期，无需重复执行")
            return

        # 构造号码
        d1 = str(latest.first_digit)
        d2 = str(latest.second_digit)
        d3 = str(latest.third_digit)

        original_number = f"{d1}{d2}{d3}"

        # 标准组合（排序）
        standard_comb = ''.join(sorted([d1, d2, d3]))

        # =========================
        # sleep 计算（优化版）
        # =========================
        last_same = (
            D3AllZuComb.objects
            .filter(**{f"com_{standard_comb}": 1})
            .order_by('-id')
            .first()
        )

        if last_same:
            sleep = D3AllZuComb.objects.filter(
                id__lte=last_same.id
            ).count()
        else:
            sleep = 0

        # 初始化所有 com_xxx = 0
        data = {
            "issue": latest.issue_no,
            "original_number": original_number,
            "sleep": sleep,
        }

        for comb in all_combs:
            data[f"com_{comb}"] = 0

        # 当前组合置 1
        data[f"com_{standard_comb}"] = 1

        # 写入数据库
        obj, created = D3AllZuComb.objects.update_or_create(
            issue=latest.issue_no,
            defaults=data
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"更新完成: {latest.issue_no}, created={created}"
            )
        )
