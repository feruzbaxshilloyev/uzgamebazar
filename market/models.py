from django.db import models
from accounts.models import AccountListing
from django.contrib.auth.models import User

GAME_CHOICES = [
    ('pubg', 'PUBG Mobile'),
    ('freefire', 'Free Fire'),
    ('call_of_duty', 'Call of Duty'),
    ('fc', 'FC'),
    ('dls', 'Dream League Soccer'),
    ('efootball', 'eFootball'),
]


class Post(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(blank=True, null=True)
    game = models.CharField(max_length=20, choices=GAME_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    view = models.IntegerField(default=0, blank=True, null=True)
    like = models.IntegerField(default=0, blank=True, null=True)
    is_active = models.BooleanField(default=True, blank=True, null=True)

    def __str__(self):
        return self.rating

    def total_views(self):
        return self.view.count()

    def total_likes(self):
        return self.like.count()


class PostImage(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="posts")

    def __str__(self):
        return f"{self.post.title} rasmlari"


class PostView(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="views")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("post", "user")  # ❗ bir user bir marta


class PostLike(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("post", "user")


class Savat(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="savat")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')  # Bir user 1 postni ikki martta qo‘sholmaydi

    def __str__(self):
        return f"{self.user} - {self.post}"


class UserComment(models.Model):
    # Izoh yuboruvchi foydalanuvchi
    sender = models.ForeignKey(
        AccountListing,
        on_delete=models.CASCADE,
        related_name='sent_comments'
    )

    # Izoh qabul qiluvchi foydalanuvchi (kimga izoh qoldirilayotgani)
    receiver = models.ForeignKey(
        AccountListing,
        on_delete=models.CASCADE,
        related_name='received_comments'
    )

    # Izoh matni
    message = models.TextField(max_length=200)

    # Anonim izoh yuborish (True bo'lsa, yuboruvchi nomi ko'rinmaydi)
    is_anonymous = models.BooleanField(
        default=False,
        verbose_name="Anonim izoh"
    )

    # Izoh yaratilgan vaqt
    created_at = models.DateTimeField(auto_now_add=True)

    # Izoh faol yoki nofaol (admin tomonidan o'chirilishi mumkin)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Foydalanuvchi izohi"
        verbose_name_plural = "Foydalanuvchi izohlari"

    def __str__(self):
        if self.is_anonymous:
            return f"Anonim izoh → {self.receiver.name}"
        else:
            return f"{self.sender.name} → {self.receiver.name}"
