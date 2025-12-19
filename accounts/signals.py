from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import AccountListing


@receiver(post_save, sender=User)
def create_account_listing(sender, instance, created, **kwargs):
    if created:
        AccountListing.objects.create(user=instance)
