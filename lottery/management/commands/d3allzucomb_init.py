from django.core.management.base import BaseCommand
from itertools import combinations_with_replacement

from lottery.models import (
    Fucai3dHistory,
    D3AllZuComb
)


class Command(BaseCommand):

    help = '更新 D3AllZuComb'

    def handle(self, *args, **kwargs):

        # 所有组合
        all_combs = [
            ''.join(map(str, c))
            for c in combinations_with_replacement(range(10), 3)
        ]

        # 记录上次出现位置
        last_seen = {}

        # 按开奖顺序
        histories = (
            Fucai3dHistory.objects
            .all()
            .order_by('id')
        )

        current_index = 0

        for history in histories:

            current_index += 1

            d1 = str(history.first_digit)
            d2 = str(history.second_digit)
            d3 = str(history.third_digit)

            # 原始号码
            original_number = f'{d1}{d2}{d3}'

            # 标准组合
            standard_comb = ''.join(
                sorted([d1, d2, d3])
            )

            # sleep计算
            if standard_comb in last_seen:
                sleep = current_index - last_seen[standard_comb]
            else:
                sleep = 0

            last_seen[standard_comb] = current_index

            # 更新字段
            update_data = {
                'original_number': original_number,
                'sleep': sleep,
            }

            # 全部com置0
            for comb in all_combs:
                update_data[f'com_{comb}'] = 0

            # 当前组合置1
            update_data[f'com_{standard_comb}'] = 1

            # 查找是否存在
            obj = D3AllZuComb.objects.filter(
                issue=history.issue_no
            ).first()

            # 存在则更新
            if obj:

                for key, value in update_data.items():
                    setattr(obj, key, value)

                obj.save()

            # 不存在则创建
            else:

                D3AllZuComb.objects.create(
                    issue=history.issue_no,
                    **update_data
                )

        self.stdout.write(
            self.style.SUCCESS('D3AllZuComb 更新完成')
        )
