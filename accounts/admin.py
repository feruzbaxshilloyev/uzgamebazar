from django.contrib import admin

from accounts.models import Game, Parollar, AccountListing, FAQQuestion
from market.models import Post

# Register your models here.
admin.site.register(Game)


@admin.register(Parollar)
class Parollar(admin.ModelAdmin):
    list_display = ['username', 'email', 'parol']


admin.site.register(Post)


@admin.register(AccountListing)
class AccountListing(admin.ModelAdmin):
    list_display = ['id', 'user', 'name', 'soname', 'contact', 'like', 'report']


@admin.register(FAQQuestion)
class FAQQuestionAdmin(admin.ModelAdmin):
    list_display = ['email', 'question_short', 'is_answered', 'created_at']
    list_filter = ['is_answered', 'created_at']
    search_fields = ['email', 'question']
    list_editable = ['is_answered']

    def question_short(self, obj):
        return obj.question[:100] + '...' if len(obj.question) > 100 else obj.question

    question_short.short_description = 'Savol'
