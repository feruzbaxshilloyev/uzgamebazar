from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'rec', 'mes_preview', 'is_image', 'is_view', 'created')
    list_filter = ('is_image', 'is_update', 'is_view', 'created', 'user', 'rec')
    search_fields = ('user__username', 'rec__username', 'mes')
    readonly_fields = ('created', 'is_update')
    date_hierarchy = 'created'

    def mes_preview(self, obj):
        if obj.is_image:
            return "📷 Rasm"
        return obj.mes[:50] + ('...' if len(obj.mes) > 50 else '')

    mes_preview.short_description = 'Xabar'