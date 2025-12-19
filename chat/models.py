# chat/models.py (agar chat app ichida bo'lsa)
from django.db import models
from django.conf import settings
from django.utils import timezone


class Message(models.Model):
    # Post ga bog'lanish (agar Post modeli boshqa appda bo'lsa)
    post = models.ForeignKey(
        'market.Post',  # yoki 'post.Post' - qaysi appda ekanligiga qarab
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    is_reply = models.BooleanField(default=False, blank=True, null=True)
    reply = models.IntegerField(blank=True, null=True)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sender"
    )

    rec = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="receiver"
    )

    mes = models.TextField(blank=True, null=True)
    is_image = models.BooleanField(default=False, blank=True, null=True)
    image = models.FileField(upload_to="messages", blank=True, null=True)  # "posts" o'rniga "messages"
    is_update = models.BooleanField(default=False, blank=True, null=True)
    is_view = models.BooleanField(default=False, blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created']
        verbose_name = 'Xabar'
        verbose_name_plural = 'Xabarlar'

    def __str__(self):
        return f"{self.user.username} -> {self.rec.username}: {self.mes[:30] if self.mes else 'Rasm'}"

    def save(self, *args, **kwargs):
        # Agar reply_id bo'lsa, is_reply ni True qilish
        if self.reply:
            self.is_reply = True

        # Agar rasm bo'lsa, is_image ni True qilish
        if self.image:
            self.is_image = True

        super().save(*args, **kwargs)