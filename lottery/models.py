from django.db import models

# Create your models here.
# lottery_app/base.py
from django.db import models

class Combination(models.Model):
    hundred = models.IntegerField(primary_key=True)
    tens = models.IntegerField(primary_key=False)
    ones = models.IntegerField(primary_key=False)

    class Meta:
        managed = False  # 告诉 Django 不要管理表的创建和删除
        db_table = 'number_000_999'  # 指定数据库中的表名

    ones = models.IntegerField()

class TimesIn3DHistory(models.Model):
    hundred = models.IntegerField()
    tens = models.IntegerField()
    ones = models.IntegerField()

    frequency = models.IntegerField()
    tolast_gap = models.IntegerField()

    last_time = models.DateField(null=True)

    last_issue = models.IntegerField()

    last_to_last = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'times_999_in_3d_history'

    def __str__(self):
        return f"{self.hundred}{self.tens}{self.ones}"


class Fucai3dHistory(models.Model):
    id = models.BigAutoField(primary_key=True)

    issue_no = models.PositiveIntegerField(unique=True, db_index=True)

    open_date = models.DateField(db_index=True)

    first_digit = models.PositiveSmallIntegerField()
    second_digit = models.PositiveSmallIntegerField()
    third_digit = models.PositiveSmallIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'fucai3dHistory'
        indexes = [
            models.Index(fields=['open_date']),
        ]
        verbose_name = "福彩3D历史开奖数据表"
        managed = False  # 告诉 Django 不要管理表的创建和删除
from django.db import models


class Every3dIssueToLast(models.Model):
    id = models.BigAutoField(primary_key=True)

    hundred = models.PositiveSmallIntegerField(db_index=True)
    tens = models.PositiveSmallIntegerField(db_index=True)
    ones = models.PositiveSmallIntegerField(db_index=True)

    issue = models.PositiveIntegerField(unique=True, db_index=True)

    same_to_last = models.PositiveIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False  # 告诉 Django 不要管理表的创建和删除
        db_table = 'every_3dissue_tolast'
        indexes = [
            models.Index(fields=['hundred', 'tens', 'ones']),
            models.Index(fields=['issue']),
        ]




class D3AllZuComb(models.Model):
    issue = models.CharField(max_length=20)  # 期号
    original_number = models.CharField(max_length=10)  # 开奖号
    sleep = models.IntegerField(null=True)
    com_000 = models.IntegerField(null=True)
    com_001 = models.IntegerField(null=True)
    com_002 = models.IntegerField(null=True)
    com_003 = models.IntegerField(null=True)
    com_004 = models.IntegerField(null=True)
    com_005 = models.IntegerField(null=True)
    com_006 = models.IntegerField(null=True)
    com_007 = models.IntegerField(null=True)
    com_008 = models.IntegerField(null=True)
    com_009 = models.IntegerField(null=True)
    com_011 = models.IntegerField(null=True)
    com_012 = models.IntegerField(null=True)
    com_013 = models.IntegerField(null=True)
    com_014 = models.IntegerField(null=True)
    com_015 = models.IntegerField(null=True)
    com_016 = models.IntegerField(null=True)
    com_017 = models.IntegerField(null=True)
    com_018 = models.IntegerField(null=True)
    com_019 = models.IntegerField(null=True)
    com_022 = models.IntegerField(null=True)
    com_023 = models.IntegerField(null=True)
    com_024 = models.IntegerField(null=True)
    com_025 = models.IntegerField(null=True)
    com_026 = models.IntegerField(null=True)
    com_027 = models.IntegerField(null=True)
    com_028 = models.IntegerField(null=True)
    com_029 = models.IntegerField(null=True)
    com_033 = models.IntegerField(null=True)
    com_034 = models.IntegerField(null=True)
    com_035 = models.IntegerField(null=True)
    com_036 = models.IntegerField(null=True)
    com_037 = models.IntegerField(null=True)
    com_038 = models.IntegerField(null=True)
    com_039 = models.IntegerField(null=True)
    com_044 = models.IntegerField(null=True)
    com_045 = models.IntegerField(null=True)
    com_046 = models.IntegerField(null=True)
    com_047 = models.IntegerField(null=True)
    com_048 = models.IntegerField(null=True)
    com_049 = models.IntegerField(null=True)
    com_055 = models.IntegerField(null=True)
    com_056 = models.IntegerField(null=True)
    com_057 = models.IntegerField(null=True)
    com_058 = models.IntegerField(null=True)
    com_059 = models.IntegerField(null=True)
    com_066 = models.IntegerField(null=True)
    com_067 = models.IntegerField(null=True)
    com_068 = models.IntegerField(null=True)
    com_069 = models.IntegerField(null=True)
    com_077 = models.IntegerField(null=True)
    com_078 = models.IntegerField(null=True)
    com_079 = models.IntegerField(null=True)
    com_088 = models.IntegerField(null=True)
    com_089 = models.IntegerField(null=True)
    com_099 = models.IntegerField(null=True)
    com_111 = models.IntegerField(null=True)
    com_112 = models.IntegerField(null=True)
    com_113 = models.IntegerField(null=True)
    com_114 = models.IntegerField(null=True)
    com_115 = models.IntegerField(null=True)
    com_116 = models.IntegerField(null=True)
    com_117 = models.IntegerField(null=True)
    com_118 = models.IntegerField(null=True)
    com_119 = models.IntegerField(null=True)
    com_122 = models.IntegerField(null=True)
    com_123 = models.IntegerField(null=True)
    com_124 = models.IntegerField(null=True)
    com_125 = models.IntegerField(null=True)
    com_126 = models.IntegerField(null=True)
    com_127 = models.IntegerField(null=True)
    com_128 = models.IntegerField(null=True)
    com_129 = models.IntegerField(null=True)
    com_133 = models.IntegerField(null=True)
    com_134 = models.IntegerField(null=True)
    com_135 = models.IntegerField(null=True)
    com_136 = models.IntegerField(null=True)
    com_137 = models.IntegerField(null=True)
    com_138 = models.IntegerField(null=True)
    com_139 = models.IntegerField(null=True)
    com_144 = models.IntegerField(null=True)
    com_145 = models.IntegerField(null=True)
    com_146 = models.IntegerField(null=True)
    com_147 = models.IntegerField(null=True)
    com_148 = models.IntegerField(null=True)
    com_149 = models.IntegerField(null=True)
    com_155 = models.IntegerField(null=True)
    com_156 = models.IntegerField(null=True)
    com_157 = models.IntegerField(null=True)
    com_158 = models.IntegerField(null=True)
    com_159 = models.IntegerField(null=True)
    com_166 = models.IntegerField(null=True)
    com_167 = models.IntegerField(null=True)
    com_168 = models.IntegerField(null=True)
    com_169 = models.IntegerField(null=True)
    com_177 = models.IntegerField(null=True)
    com_178 = models.IntegerField(null=True)
    com_179 = models.IntegerField(null=True)
    com_188 = models.IntegerField(null=True)
    com_189 = models.IntegerField(null=True)
    com_199 = models.IntegerField(null=True)
    com_222 = models.IntegerField(null=True)
    com_223 = models.IntegerField(null=True)
    com_224 = models.IntegerField(null=True)
    com_225 = models.IntegerField(null=True)
    com_226 = models.IntegerField(null=True)
    com_227 = models.IntegerField(null=True)
    com_228 = models.IntegerField(null=True)
    com_229 = models.IntegerField(null=True)
    com_233 = models.IntegerField(null=True)
    com_234 = models.IntegerField(null=True)
    com_235 = models.IntegerField(null=True)
    com_236 = models.IntegerField(null=True)
    com_237 = models.IntegerField(null=True)
    com_238 = models.IntegerField(null=True)
    com_239 = models.IntegerField(null=True)
    com_244 = models.IntegerField(null=True)
    com_245 = models.IntegerField(null=True)
    com_246 = models.IntegerField(null=True)
    com_247 = models.IntegerField(null=True)
    com_248 = models.IntegerField(null=True)
    com_249 = models.IntegerField(null=True)
    com_255 = models.IntegerField(null=True)
    com_256 = models.IntegerField(null=True)
    com_257 = models.IntegerField(null=True)
    com_258 = models.IntegerField(null=True)
    com_259 = models.IntegerField(null=True)
    com_266 = models.IntegerField(null=True)
    com_267 = models.IntegerField(null=True)
    com_268 = models.IntegerField(null=True)
    com_269 = models.IntegerField(null=True)
    com_277 = models.IntegerField(null=True)
    com_278 = models.IntegerField(null=True)
    com_279 = models.IntegerField(null=True)
    com_288 = models.IntegerField(null=True)
    com_289 = models.IntegerField(null=True)
    com_299 = models.IntegerField(null=True)
    com_333 = models.IntegerField(null=True)
    com_334 = models.IntegerField(null=True)
    com_335 = models.IntegerField(null=True)
    com_336 = models.IntegerField(null=True)
    com_337 = models.IntegerField(null=True)
    com_338 = models.IntegerField(null=True)
    com_339 = models.IntegerField(null=True)
    com_344 = models.IntegerField(null=True)
    com_345 = models.IntegerField(null=True)
    com_346 = models.IntegerField(null=True)
    com_347 = models.IntegerField(null=True)
    com_348 = models.IntegerField(null=True)
    com_349 = models.IntegerField(null=True)
    com_355 = models.IntegerField(null=True)
    com_356 = models.IntegerField(null=True)
    com_357 = models.IntegerField(null=True)
    com_358 = models.IntegerField(null=True)
    com_359 = models.IntegerField(null=True)
    com_366 = models.IntegerField(null=True)
    com_367 = models.IntegerField(null=True)
    com_368 = models.IntegerField(null=True)
    com_369 = models.IntegerField(null=True)
    com_377 = models.IntegerField(null=True)
    com_378 = models.IntegerField(null=True)
    com_379 = models.IntegerField(null=True)
    com_388 = models.IntegerField(null=True)
    com_389 = models.IntegerField(null=True)
    com_399 = models.IntegerField(null=True)
    com_444 = models.IntegerField(null=True)
    com_445 = models.IntegerField(null=True)
    com_446 = models.IntegerField(null=True)
    com_447 = models.IntegerField(null=True)
    com_448 = models.IntegerField(null=True)
    com_449 = models.IntegerField(null=True)
    com_455 = models.IntegerField(null=True)
    com_456 = models.IntegerField(null=True)
    com_457 = models.IntegerField(null=True)
    com_458 = models.IntegerField(null=True)
    com_459 = models.IntegerField(null=True)
    com_466 = models.IntegerField(null=True)
    com_467 = models.IntegerField(null=True)
    com_468 = models.IntegerField(null=True)
    com_469 = models.IntegerField(null=True)
    com_477 = models.IntegerField(null=True)
    com_478 = models.IntegerField(null=True)
    com_479 = models.IntegerField(null=True)
    com_488 = models.IntegerField(null=True)
    com_489 = models.IntegerField(null=True)
    com_499 = models.IntegerField(null=True)
    com_555 = models.IntegerField(null=True)
    com_556 = models.IntegerField(null=True)
    com_557 = models.IntegerField(null=True)
    com_558 = models.IntegerField(null=True)
    com_559 = models.IntegerField(null=True)
    com_566 = models.IntegerField(null=True)
    com_567 = models.IntegerField(null=True)
    com_568 = models.IntegerField(null=True)
    com_569 = models.IntegerField(null=True)
    com_577 = models.IntegerField(null=True)
    com_578 = models.IntegerField(null=True)
    com_579 = models.IntegerField(null=True)
    com_588 = models.IntegerField(null=True)
    com_589 = models.IntegerField(null=True)
    com_599 = models.IntegerField(null=True)
    com_666 = models.IntegerField(null=True)
    com_667 = models.IntegerField(null=True)
    com_668 = models.IntegerField(null=True)
    com_669 = models.IntegerField(null=True)
    com_677 = models.IntegerField(null=True)
    com_678 = models.IntegerField(null=True)
    com_679 = models.IntegerField(null=True)
    com_688 = models.IntegerField(null=True)
    com_689 = models.IntegerField(null=True)
    com_699 = models.IntegerField(null=True)
    com_777 = models.IntegerField(null=True)
    com_778 = models.IntegerField(null=True)
    com_779 = models.IntegerField(null=True)
    com_788 = models.IntegerField(null=True)
    com_789 = models.IntegerField(null=True)
    com_799 = models.IntegerField(null=True)
    com_888 = models.IntegerField(null=True)
    com_889 = models.IntegerField(null=True)
    com_899 = models.IntegerField(null=True)
    com_999 = models.IntegerField(null=True)

    class Meta:
        managed = False  # 告诉 Django 不要管理表的创建和删除
        db_table = 'D3AllZuComb'
