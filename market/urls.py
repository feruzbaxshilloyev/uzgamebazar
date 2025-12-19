from django.urls import path
from .views import *
# from .vw import *

app_name = 'post'
urlpatterns = [
    # path('chat/', chat_list, name='chat_u'),
    # path('<int:user_id>/', chat_detail, name='chat_detail'),
    # path('send/', send_message, name='send_message'),
    # path('message/<int:user_id>/send/', send_message_ajax, name='send_message_ajax'),
    # path('message/<int:message_id>/edit/', edit_message, name='edit_message'),
    # path('message/<int:message_id>/delete/', delete_message, name='delete_message'),
    # path('<int:user_id>/unread/', get_unread_count, name='get_unread_count'),
    # path('message/<int:message_id>/read/', mark_as_read, name='mark_as_read'),
    # path('<int:user_id>/read-all/', mark_all_as_read, name='mark_all_as_read'),
    # path('<int:user_id>/new/<int:last_message_id>/', get_new_messages, name='get_new_messages'),
    path('create/', create_post, name="create"),
    path('', post_list, name='post_list'),  # asosiy sahifa
    path('<int:id>/', post_detail, name='post_detail'),  # id bo‘yicha batafsil ko‘rish
    path('image/<int:id>/', image_detail, name="image_detail"),
    path('s/<int:id>/', post_like, name='like'),
    path("cart/add/<int:id>/", add_to_cart, name="add_cart"),
    path("cart/", cart_view, name="cart"),
    path("likes/", like_view, name="like"),
    path("uprof/<int:id>/", user_profile_view, name="uprof"),
    path("cart/remove/<int:id>/", remove_from_cart, name="remove_from_cart"),
    path('profile/like/<int:id>/', profile_like, name='profile_like'),
    path('profile/report/<int:id>/', profile_report, name='profile_report'),
    path('feedback/<int:id>/', feedback_users, name='feedback'),
    # path('chat/', chat_list, name='chat_u'),
    # path('chat/<int:id>/', chat_view, name='chat'),
    # path("messages/", message_users_list, name="message_users"),

    # --- Chat oynasi ---
    # path("chat/<int:user_id>/", chat_view, name="chat"),

    # --- Xabar yuborish ---
    # path("chat/<int:user_id>/send/", send_message, name="send_message"),

    # --- Xabarni o‘qilgan qilish ---
    # path("message/view/<int:msg_id>/", mark_as_viewed, name="mark_view"),

    # --- Xabarni tahrirlash ---
    # path("message/update/<int:msg_id>/", update_message, name="update_message"),

    # --- Xabarni o‘chirish ---
    # path('message/<int:message_id>/delete/', delete_message, name='delete_message'),
    # path('message/<int:message_id>/edit/', edit_post, name='edit_message'),

    # --- Xabarga javob yozish ---
    # path("message/reply/<int:msg_id>/", reply_message, name="reply_message"),

    # --- Post orqali chatga kirish (elon orqali) ---
    # path("chat/from_post/<int:post_id>/<int:owner_id>/", chat_from_post, name="chat_from_post"),
    path('kategoriya/<int:cat_id>/', kategoriya_detail, name='kategoriya_detail'),
    path("my-posts/", my_posts, name="my_posts"),
    path("uposts/<int:id>/", uposts, name="uposts"),
    path("comment/<int:user_id>/", add_comment, name='comment'),
    path('edit/<int:post_id>/', edit_post, name='edit_post'),
    path('delete/<int:post_id>/', delete_post, name='delete_post'),

]