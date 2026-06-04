from django.core.management.base import BaseCommand
from django.db import connection
from lottery.models import Fucai3dHistory, Every3dIssueToLast


class Command(BaseCommand):
    def handle(self, *args, **options):

        qs = Fucai3dHistory.objects.all().order_by("issue_no")

        # ✅ 强制彻底清空 + 重置ID
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE TABLE every_3dissue_tolast")

        last_index_map = {}
        results = []

        index = 0

        for row in qs:
            key = (row.first_digit, row.second_digit, row.third_digit)

            same_to_last = index - last_index_map[key] if key in last_index_map else 0

            results.append(
                Every3dIssueToLast(
                    hundred=row.first_digit,
                    tens=row.second_digit,
                    ones=row.third_digit,
                    issue=row.issue_no,
                    same_to_last=same_to_last
                )
            )

            last_index_map[key] = index
            index += 1

        Every3dIssueToLast.objects.bulk_create(results, batch_size=2000)

        self.stdout.write(f"OK {len(results)} rows")
