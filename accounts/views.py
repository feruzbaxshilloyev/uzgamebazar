from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout, update_session_auth_hash

from chat.models import Message
from market.views import calculate_trust_score_log
from market.models import Post, GAME_CHOICES
from .forms import LoginForm, RegisterForm, AccountListingForm
from .models import AccountListing, Game, ListingImage, Parollar, FAQQuestion
from django.contrib import messages


def image(request):
    return render(request, 'accounts/image.html')


def contact(request):
    return render(request, 'accounts/conatct.html')


def home(request):
    # filter qo'shish: ?game=PUBG kabi
    game_q = request.GET.get('game')
    admin = False
    if request.user.username == 'admin':
        admin = True
    listings = Post.objects.filter(is_active=True).order_by('-like')
    ls = [i.game for i in listings]
    if game_q:
        listings = listings.filter(game=game_q)
    games = [i[0] for i in GAME_CHOICES]
    return render(request, 'accounts/home.html', {'admin': admin, 'listings': listings, 'games': games})


def listing_detail(request, pk):
    item = get_object_or_404(AccountListing, pk=pk)
    return render(request, 'accounts/listing_detail.html', {'item': item})


# @login_required
# def create_listing(request):
#     games = Game.objects.all()
#     if request.method == "POST":
#         title = request.POST.get('title')
#         price = request.POST.get('price') or 0
#         description = request.POST.get('description', '')
#         contact = request.POST.get('contact', '')
#         game_id = request.POST.get('game')
#
#         listing = AccountListing.objects.create(
#             user=request.user,
#             game_id=game_id,
#             title=title,
#             price=price,
#             description=description,
#             contact=contact,
#         )
#
#         # multiple images handling
#         images = request.FILES.getlist('images')
#         for img in images:
#             ListingImage.objects.create(listing=listing, image=img)
#
#         messages.success(request, "E'loningiz joylandi!")
#         return redirect('home')
#
#     return render(request, 'accounts/create_listing.html', {'games': games})


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            p = Parollar.objects.create(username=form.cleaned_data["username"], email=form.cleaned_data["email"],
                                        parol=form.cleaned_data["password1"])
            p.save()
            user.set_password(form.cleaned_data["password1"])
            user.save()
            # acc = AccountListing.objects.create(user=user)
            # acc.save()
            messages.success(request, "Akkaunt muvaffaqiyatli yaratildi!")
            return redirect("acc:login")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


def login(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            alll = AccountListing.objects.filter(user=user)
            if len(alll) != 0 and len(alll) >= 2:
                asas = alll[0]
                asas.delete()
            acc = get_object_or_404(AccountListing, user=user)
            acc.is_active = True
            acc.save()
            return redirect("acc:home")
    else:
        form = LoginForm()

    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout(request):
    user = request.user

    try:
        # Foydalanuvchi uchun AccountListing obyektini topish
        acc = get_object_or_404(AccountListing, user=user)

        # Foydalanuvchini logout qilish
        auth_logout(request)

        # AccountListing ni yangilash (agar is_active maydoni mavjud bo'lsa)
        acc.is_active = False
        acc.save()
        print("logout->")
        print(acc.is_active)

        messages.success(request, "Muvaffaqiyatli chiqildi!")
        return redirect("acc:login")

    except Exception as e:
        # Agar AccountListing topilmasa yoki xatolik bo'lsa
        print(f"Logout error: {e}")
        auth_logout(request)
        messages.info(request, "Muvaffaqiyatli chiqildi!")
        return redirect("acc:login")


@login_required
def profile_view(request):
    listing = AccountListing.objects.filter(user=request.user).first()
    cl = calculate_trust_score_log(listing.like, listing.report)
    unread_count = Message.objects.filter(
        rec=request.user,
        is_view=False
    ).count()
    return render(request, "accounts/profile.html", {'unread_count': unread_count, 'cl': cl, "listing": listing})


@login_required
def profile_update_view(request):
    listing = AccountListing.objects.filter(user=request.user).first()

    if not listing:
        # Agar hali yo‘q bo‘lsa yangi yaratib beradi
        listing = AccountListing.objects.create(user=request.user)

    if request.method == "POST":
        form = AccountListingForm(request.POST, request.FILES, instance=listing)
        if form.is_valid():
            form.save()
            return redirect("acc:profile")
    else:
        form = AccountListingForm(instance=listing)

    return render(request, "accounts/profile_update.html", {"form": form})


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Sessiyani yangilash (logout bo'lmasligi uchun)
            update_session_auth_hash(request, user)
            messages.success(request, 'Parolingiz muvaffaqiyatli o\'zgartirildi!')
            return redirect('acc:profile')
        else:
            # Xatoliklarni ko'rsatish
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/password.html', {'form': form})


from django.shortcuts import render


def terms_of_service(request):
    """Foydalanish shartlari sahifasi"""
    context = {
        'title': 'Foydalanish Shartlari',
        'last_updated': '18-dekabr, 2024',
    }
    return render(request, 'accounts/terms.html', context)


def privacy_policy(request):
    """Maxfiylik siyosati sahifasi"""
    context = {
        'title': 'Maxfiylik Siyosati',
        'last_updated': '18-dekabr, 2024',
    }
    return render(request, 'accounts/privacy.html', context)


def help_center(request):
    """Yordam markazi sahifasi"""
    context = {
        'title': 'Yordam Markazi',
        'categories': [
            {'name': 'Hisob', 'icon': '👤'},
            {'name': 'To\'lov', 'icon': '💳'},
            {'name': 'Hisob-kitob', 'icon': '📊'},
            {'name': 'Texnik', 'icon': '🔧'},
        ]
    }
    return render(request, 'accounts/help.html', context)


def faq(request):
    """Ko'p beriladigan savollar sahifasi"""
    faq_items = [
        {
            'question': 'Hisob qanday ochiladi?',
            'answer': 'Bosh sahifadagi "Ro\'yxatdan o\'tish" tugmasini bosing va kerakli ma\'lumotlarni kiriting.'
        },

        {
            'question': 'Parolni qanday tiklash mumkin?',
            'answer': 'Kirish sahifasida "Parolni unutdingizmi?" havolasini bosing va elektron pochtangizga yo\'riqnoma yuboriladi.'
        },
        {
            'question': 'Qanday kontakt orqali bog\'lanish mumkin?',
            'answer': 'uzgamebazar@gmail.com elektron pochtasi yoki +998904514551 telefon raqami orqali bog\'lanishingiz mumkin.'
        },
        {
            'question': "Men e'lon bermoqchi bo'lgan o'yin o'yinlar royxatida yo'q?",
            'answer': "E'lon berish bo'limida admin bilan bo'glanish qismi ko'rsatilgan"
        },
    ]

    context = {
        'title': 'Ko\'p Beriladigan Savollar',
        'faqs': faq_items,
    }
    return render(request, 'accounts/faq.html', context)


# views.py
from django.core.mail import send_mail


def send_question(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        question = request.POST.get('question')

        # Yoki savolni database ga saqlash
        FAQQuestion.objects.create(
            email=email,
            question=question,
            is_answered=False
        )
