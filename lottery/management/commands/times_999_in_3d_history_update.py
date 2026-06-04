from django.core.management.base import BaseCommand
from django.db import connection
from datetime import date


class Command(BaseCommand):
    help = "Stable update for times_999_in_3D_history from fucai3dHistory"

    def handle(self, *args, **options):

        self.stdout.write("Loading fucai3dHistory...")

        # =========================
        # 1. 读取历史数据
        # =========================
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT issue_no, open_date, first_digit, second_digit, third_digit
                FROM fucai3dHistory
                ORDER BY issue_no ASC
            """)
            rows = cursor.fetchall()

        if not rows:
            self.stdout.write(self.style.ERROR("No data found"))
            return

        latest_idx = len(rows) - 1

        # =========================
        # 2. 初始化 000~999
        # =========================
        stats = {}

        for h in range(10):
            for t in range(10):
                for o in range(10):
                    key = f"{h}{t}{o}"
                    stats[key] = {
                        "hundred": h,
                        "tens": t,
                        "ones": o,
                        "frequency": 0,
                        "occ_idx": [],
                        "occ_issue": [],
                        "occ_date": [],
                    }

        # =========================
        # 3. 统计历史出现
        # =========================
        for idx, (issue_no, open_date, d1, d2, d3) in enumerate(rows):

            key = f"{d1}{d2}{d3}"
            s = stats.get(key)

            if s is None:
                continue

            s["frequency"] += 1
            s["occ_idx"].append(idx)
            s["occ_issue"].append(issue_no)
            s["occ_date"].append(open_date)

        # =========================
        # 4. 写入数据库
        # =========================
        with connection.cursor() as cursor:

            for key, s in stats.items():

                occ = s["occ_idx"]

                # -------------------------
                # last appearance
                # -------------------------
                if occ:
                    last_idx = occ[-1]
                    last_issue = s["occ_issue"][-1]
                    last_date = s["occ_date"][-1]
                else:
                    last_idx = None
                    last_issue = 0
                    last_date = None

                # -------------------------
                # gap（距离最新一期）
                # -------------------------
                tolast_gap = (latest_idx - last_idx) if last_idx is not None else 0

                # -------------------------
                # last_to_last（间隔）
                # -------------------------
                if len(occ) >= 2:
                    last_to_last = occ[-1] - occ[-2]
                else:
                    last_to_last = 0

                # -------------------------
                # DATE 安全处理（核心修复）
                # -------------------------
                if isinstance(last_date, date):
                    safe_last_time = last_date
                else:
                    safe_last_time = None

                # -------------------------
                # UPDATE
                # -------------------------
                cursor.execute("""
                    UPDATE times_999_in_3D_history
                    SET
                        frequency = %s,
                        tolast_gap = %s,
                        last_time = %s,
                        last_issue = %s,
                        last_to_last = %s
                    WHERE hundred = %s AND tens = %s AND ones = %s
                """, [
                    s["frequency"],
                    tolast_gap,
                    safe_last_time,
                    last_issue,
                    last_to_last,
                    s["hundred"],
                    s["tens"],
                    s["ones"],
                ])

        self.stdout.write(self.style.SUCCESS("Stable update completed successfully"))
