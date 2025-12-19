from django.urls import path
from .views import *
app_name = 'acc'
urlpatterns = [
    path('', home, name='home'),
    path('gamebazar/', image, name='image'),
    path('contact/', contact, name='contact'),
    path('login/', login, name="login"),
    path('register/', register, name="register"),
    path('logout/', logout, name="logout"),
    path("profile/", profile_view, name="profile"),
    path("profile/update/", profile_update_view, name="profile_update"),
    path('password-reset/', change_password, name="chp"),
    path('terms/', terms_of_service, name='terms'),
    path('privacy/', privacy_policy, name='privacy'),
    path('help/', help_center, name='help'),
    path('faq/', faq, name='faq'),


]
