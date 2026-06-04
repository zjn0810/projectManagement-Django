from django.test import SimpleTestCase
from django.urls import reverse

from lottery.management.commands.sync_shuangseqiu import parse_history_line, parse_history_text


class LotteryViewTests(SimpleTestCase):
    def test_lottery_index_page_loads(self):
        response = self.client.get(reverse("lottery:index"))

        self.assertEqual(response.status_code, 200)


class ShuangseqiuSyncTests(SimpleTestCase):
    def test_parse_history_line_maps_source_fields(self):
        line = (
            "2026059 2026-05-26 08 16 26 28 29 30 15 "
            "16 26 29 28 30 08 "
            "392773558 1139990273 "
            "3 10000000 138 441123 1082 3000 59810 200 "
            "1242643 10 8313970 5 9432195 5"
        )

        row = parse_history_line(line)

        self.assertEqual(row.issue_no, 2026059)
        self.assertEqual(row.open_date.isoformat(), "2026-05-26")
        self.assertEqual(
            [row.red1, row.red2, row.red3, row.red4, row.red5, row.red6, row.blue],
            [8, 16, 26, 28, 29, 30, 15],
        )
        self.assertEqual(row.sales_amount, 392773558)
        self.assertEqual(row.jackpot_amount, 1139990273)
        self.assertEqual(row.first_prize_count, 3)
        self.assertEqual(row.first_prize_amount, 10000000)
        self.assertEqual(row.second_prize_count, 138)
        self.assertEqual(row.second_prize_amount, 441123)
        self.assertEqual(row.sixth_prize_count, 8313970)
        self.assertEqual(row.sixth_prize_amount, 5)
        self.assertEqual(row.extra_prize_count, 9432195)
        self.assertEqual(row.extra_prize_amount, 5)

    def test_parse_history_text_keeps_latest_row_last(self):
        text = "\n".join(
            [
                "2026058 2026-05-24 01 04 07 21 29 30 01 29 01 21 04 07 30 425121686 1154771516 9 6504451 154 351689 1811 3000 84493 200 1486079 10 11106502 5 9576886 5",
                "2026059 2026-05-26 08 16 26 28 29 30 15 16 26 29 28 30 08 392773558 1139990273 3 10000000 138 441123 1082 3000 59810 200 1242643 10 8313970 5 9432195 5",
            ]
        )

        result = parse_history_text(text)

        self.assertEqual(result.rows[-1].issue_no, 2026059)
