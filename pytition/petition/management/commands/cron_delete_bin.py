from django.core.management.base import BaseCommand
from petition.models import Petition
from django.utils import timezone
from datetime import timedelta

### Command to launch with cron to delete petitions after 3 months in the bin ###
class Command(BaseCommand):
    help = "launch cron script to delete petitions in the bin permanently after expiration."

    def handle(self, *args, **options):
        petitions_in_bin = Petition.objects.all().filter(in_bin_date__isnull=False)
        number_of_days_for_expiration = 90 # petitions are permanently deleted after 3 months in the bin

        for petition in petitions_in_bin:
            limit_date = timezone.now() - timedelta(seconds=number_of_days_for_expiration)
            if petition.in_bin_date <= limit_date:
                petition.delete()