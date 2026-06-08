from django.core.management.base import BaseCommand
from projectManage.services.mail_service import (
    send_daily_unfinished_report,
)


class Command(BaseCommand):

    def handle(self, *args, **kwargs):
        send_daily_unfinished_report()
