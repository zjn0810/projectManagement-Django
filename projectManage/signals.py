from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


@receiver(user_logged_in)
def send_login_notify(sender, request, user, **kwargs):

    if user.is_superuser:
        return

    subject = f"[登录提醒] {user.username} 已登录系统"

    message = f"""
项目交付管理平台用户登录提醒：

用户名：{user.username}
邮箱：{user.email or '-'}
IP：{request.META.get('HTTP_X_FORWARDED_FOR') or request.META.get('REMOTE_ADDR')}
"""

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            settings.REPAIR_NOTIFY_EMAILS,
            fail_silently=True   # 🔥关键：不能让邮件失败影响登录
        )
    except Exception as e:
        logger.exception("login notify email failed: %s", e)
