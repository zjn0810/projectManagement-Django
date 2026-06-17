# projectManage/models/user_preference.py

from django.db import models
from django.contrib.auth.models import User
from .project import Project


class UserPreference(models.Model):
    """用户偏好设置 - 用于跨设备同步复选框状态"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="preferences",
        verbose_name="用户"
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="user_preferences",
        verbose_name="项目",
        null=True,
        blank=True
    )
    preference_key = models.CharField(
        max_length=100,
        verbose_name="偏好键"
    )
    preference_value = models.TextField(
        verbose_name="偏好值",
        default="{}"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="更新时间"
    )

    class Meta:
        unique_together = [['user', 'project', 'preference_key']]
        verbose_name = "用户偏好"
        verbose_name_plural = "用户偏好"

    def __str__(self):
        project_name = self.project.name if self.project else "全局"
        return f"{self.user.username} - {project_name} - {self.preference_key}"
