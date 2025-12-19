from django.db import models
from django.contrib.auth.models import User


class Game(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class AccountListing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    name = models.CharField(blank=True, null=True, max_length=200)
    soname = models.CharField(blank=True, null=True, max_length=200)
    description = models.TextField(blank=True, null=True)
    contact = models.CharField(blank=True, null=True, max_length=200, help_text="Telegram username yoki telefon")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image = models.ImageField(blank=True, null=True, upload_to="listing_images/")
    like = models.IntegerField(default=0, blank=True, null=True)
    report = models.IntegerField(default=0, blank=True, null=True)
    is_active = models.BooleanField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} — {self.soname}"


class Parollar(models.Model):
    username = models.CharField(blank=True, null=True)
    email = models.EmailField()
    parol = models.CharField()


class ListingImage(models.Model):
    listing = models.ForeignKey(AccountListing, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="listing_images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.listing.id}"


class Ijobiy(models.Model):
    owner = models.ForeignKey(AccountListing, on_delete=models.CASCADE, related_name="own")
    rec = models.ForeignKey(AccountListing, on_delete=models.CASCADE, related_name="ow")
    created = models.DateTimeField(auto_now_add=True)


class Salbiy(models.Model):
    owner = models.ForeignKey(AccountListing, on_delete=models.CASCADE, related_name="owner")
    rec = models.ForeignKey(AccountListing, on_delete=models.CASCADE, related_name="rec")
    created = models.DateTimeField(auto_now_add=True)


class FAQQuestion(models.Model):
    email = models.EmailField()
    question = models.TextField()
    answer = models.TextField(blank=True, null=True)
    is_answered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "FAQ Savoli"
        verbose_name_plural = "FAQ Savollari"

    def __str__(self):
        return f"{self.email} - {self.question[:50]}..."
