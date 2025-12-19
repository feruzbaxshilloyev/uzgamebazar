from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    # ... boshqa URL lar

    # Chat URLs
    path('chat/', views.chat_list, name='chats'),
    path('chat/search/', views.search_chats, name='search_chats'),
    path('chat/<int:user_id>/', views.chat_detail, name='chat_detail'),
    path('chat/send/', views.send_message, name='send_message'),
    path('message/<int:message_id>/edit/', views.edit_message, name='edit_message'),
    path('message/<int:message_id>/delete/', views.delete_message, name='delete_message'),
    path('chat/<int:user_id>/new/<int:last_message_id>/', views.get_new_messages, name='get_new_messages'),
    path('chat/<int:user_id>/unread/', views.get_unread_count, name='get_unread_count'),
    path('chat/mark-all-read/', views.mark_all_chats_read, name='mark_all_chats_read'),
]