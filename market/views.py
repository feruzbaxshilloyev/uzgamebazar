from django.core.paginator import Paginator
from django.http import JsonResponse
from django.utils import timezone

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import PostForm, PostImageForm
from .models import PostImage, Post, PostView, PostLike, Savat, GAME_CHOICES, UserComment
from accounts.models import AccountListing, Ijobiy, Salbiy, Game
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.models import User

import math


def calculate_trust_score_log(positive, negative):
    """
    Logarifmik penalizatsiyali ishonchlilik balli
    Har bir qo'shimcha salbiy fikr ta'siri asta-sekin kamayadi
    """
    total = positive + negative

    if total == 0:
        return 50.0

    # Asosiy ball (0-100)
    base_score = (positive / total) * 100

    # Salbiy fikrlar uchun logarifmik penalizatsiya
    if negative > 0:
        negativity_ratio = negative / (total + 1)  # +1 bo'linishda 0 dan qochish

        # Kuchli penalizatsiya: dastlabki salbiy fikrlar katta ta'sir qiladi
        # 1.8 - salbiy fikrlarning og'irlik koeffitsienti
        penalty_power = 1.8

        # Logarifmik penalizatsiya formulasi
        penalty = 50 * (1 - math.exp(-penalty_power * negativity_ratio))

        final_score = base_score - penalty
    else:
        final_score = base_score

    # Chegaralarni qo'llash
    return max(0.0, min(100.0, round(final_score, 2)))


@login_required
def create_post(request):
    if request.method == "POST":
        post_form = PostForm(request.POST)
        if post_form.is_valid():
            post = post_form.save(commit=False)
            post.owner = request.user
            post.save()

            images = request.FILES.getlist('images')  # "images" - input name bilan mos
            for image in images:
                PostImage.objects.create(post=post, image=image)

            return redirect('post:post_list')
    else:
        post_form = PostForm()

    return render(request, 'market/create_post.html', {'post_form': post_form})


def post_list(request):
    # Asosiy queryset
    posts = Post.objects.filter(is_active=True)
    ct = [i.game for i in posts]
    # Qidiruv filteri
    search_query = request.GET.get('q')
    if search_query:
        posts = posts.filter(
            Q(game__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(rating__icontains=search_query)
        )

    # Kategoriya filteri
    category_filter = request.GET.get('cat')
    if category_filter:
        print(category_filter)
        posts = posts.filter(rating=category_filter)

    # Tartiblash
    sort_by = request.GET.get('sort', 'new')
    if sort_by == 'price_asc':
        posts = posts.order_by('price')
    elif sort_by == 'price_desc':
        posts = posts.order_by('-price')
    elif sort_by == 'new':
        posts = posts.order_by('-created')
    elif sort_by == 'old':
        posts = posts.order_by('created')
    else:
        posts = posts.order_by('-created')

    # Barcha mavjud kategoriyalar (o'yinlar)

    # Game obyektlari yaratish (agar Game model bo'lmasa)
    all_games = Game.objects.filter(
        name__in=ct
    ).order_by('name')
    all_ra = [i.rating for i in Post.objects.all()]
    all_rat = []
    for i in all_ra:
        if i not in all_rat:
            all_rat.append(i)
    all_rat.sort(reverse=True)

    # Pagination
    paginator = Paginator(posts, 12)
    page = request.GET.get('page')
    posts_page = paginator.get_page(page)

    context = {
        'as': all_games,
        'ass': all_rat,
        'posts': posts_page,
        'total_count': posts.count(),
        'search_query': search_query,
        'selected_category': category_filter,
        'selected_sort': sort_by,
    }

    return render(request, 'market/post_list.html', context)


def post_detail(request, id):
    post = get_object_or_404(Post, pk=id)
    foy = AccountListing.objects.get(user=post.owner)
    try:
        use = get_object_or_404(AccountListing, user=request.user)
    except Exception as e:
        # Agar AccountListing topilmasa yoki xatolik bo'lsa
        print(f"Logout error: {e}")
        messages.info(request, "Iltimos oldin tizimga kiring!")
        return redirect("acc:login")
    if not use.is_active:
        return redirect("acc:login")
    if request.user.is_authenticated:
        # Foydalanuvchi 1 martagina yozilsin
        obj, created = PostView.objects.get_or_create(post=post, user=request.user)
        if created:
            post.view += 1
            post.save()
    images = post.images.all()
    return render(request, 'market/post_detail.html', {'foy': foy, 'post': post, 'images': images})


def image_detail(request, id):
    image = get_object_or_404(PostImage, pk=id)
    post = image.post

    # Barcha rasmlar (id bo‘yicha tartiblangan)
    images = PostImage.objects.filter(post=post).order_by("id")

    # Index topamiz
    image_ids = list(images.values_list("id", flat=True))
    current_index = image_ids.index(id)

    # Oldingi rasm
    prev_id = image_ids[current_index - 1] if current_index > 0 else None

    # Keyingi rasm
    next_id = image_ids[current_index + 1] if current_index < len(image_ids) - 1 else None

    return render(request, "market/image_detail.html", {
        "image": image,
        "post": post,
        "prev_id": prev_id,
        "next_id": next_id,
    })


def post_like(request, id):
    post = get_object_or_404(Post, id=id)
    if not request.user.is_authenticated:
        return redirect("login")  # login bo‘lmaganlar bosa olmaydi

    obj, created = PostLike.objects.get_or_create(post=post, user=request.user)

    if not created:
        # oldin bosgan → qayta bosolmaydi
        post.like -= 1
        obj.delete()
        post.save()
        messages.warning(request, "Like qaytarib olindi")
        return redirect("post:post_detail", id=id)
    else:
        post.like += 1
        post.save()
        messages.success(request, "Like bosildi!")
        return redirect("post:post_detail", id=id)


@login_required
def add_to_cart(request, id):
    post = get_object_or_404(Post, id=id)

    cart_item, created = Savat.objects.get_or_create(
        user=request.user,
        post=post
    )

    if not created:
        messages.info(request, "Bu e'lon allaqachon savatga qo'shilgan")
    else:
        messages.success(request, "E'lon savatga qo‘shildi!")

    return redirect("post:cart")


@login_required
def cart_view(request):
    cart_items = Savat.objects.filter(user=request.user)
    total = sum(i.post.price for i in cart_items)

    return (render(request, "market/cart.html", {
        "cart_items": cart_items,
        "total": total
    }))


@login_required
def like_view(request):
    cart_items = PostLike.objects.filter(user=request.user)

    return render(request, "market/likes.html", {
        "cart_items": cart_items,
    })


@login_required
def remove_from_cart(request, id):
    item = get_object_or_404(Savat, id=id, user=request.user)
    item.delete()

    messages.warning(request, "E'lon savatdan olib tashlandi.")
    return redirect("post:cart")


def user_profile_view(request, id):
    # Berilgan user_id bo‘yicha profilni olish
    print(1)
    try:
        us = get_object_or_404(User, id=id)
    except Exception as e:
        messages.error(request, 'Foydalanuvchi ma\'lumoti to\'ldirilmagan')
        return redirect('acc:home')
    print(us.id)
    print(request.user.id)
    if us == request.user:
        return redirect('acc:profile')
    user_profile = get_object_or_404(AccountListing, user__id=id)
    cl = calculate_trust_score_log(user_profile.like, user_profile.report)
    context = {
        'cl': cl,
        'user_profile': user_profile,
    }
    return render(request, 'market/uprof.html', context)


from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect


def profile_like(request, id):
    if not request.user.is_authenticated:
        messages.error(request, "Like berish uchun tizimga kiring.")
        return redirect('login')

    profile = get_object_or_404(AccountListing, id=id)
    if profile.user == request.user:
        messages.warning(request, "O'zingizga baho berolmaysiz!")
        return redirect('acc:profile')
    ac1 = get_object_or_404(AccountListing, user=request.user)
    obj, created = Ijobiy.objects.get_or_create(owner=ac1, rec=profile)
    ij = Salbiy.objects.filter(owner=ac1, rec=profile)
    if ij:
        messages.warning(request, "Siz foydalanuvchiga salbiy fikr bildirgansiz!")
        return redirect('post:uprof', id=id)
    if not created:
        messages.warning(request, "Siz allaqachon ijobiy fikr bildirgansiz")
        return redirect('post:uprof', id=id)

    # Yangi like berildi
    profile.like = (profile.like or 0) + 1
    profile.save()
    messages.success(request, "Profilga ijobiy baho berdingiz!")
    return redirect('post:uprof', id=id)


def profile_report(request, id):
    if not request.user.is_authenticated:
        messages.error(request, "Shikoyat uchun tizimga kiring.")
        return redirect('login')

    profile = get_object_or_404(AccountListing, id=id)
    if profile.user.username == 'admin':
        messages.warning(request, "Adminga shikoyat qabul qilinmaydi😉!")
        return redirect('post:uprof', id=id)

    if profile.user == request.user:
        messages.warning(request, "O'zingizga baho berolmaysiz!")
        return redirect('acc:profile')
    ac1 = get_object_or_404(AccountListing, user=request.user)

    obj, created = Salbiy.objects.get_or_create(owner=ac1, rec=profile)
    ij = Ijobiy.objects.filter(owner=ac1, rec=profile)
    if ij:
        messages.warning(request, "Siz foydalanuvchiga ijobiy fikr bildirgansiz!")
        return redirect('post:uprof', id=id)

    if not created:
        messages.warning(request, "Siz allaqachon shikoyat qilgansiz!")
        return redirect('post:uprof', id=id)

    profile.report = (profile.report or 0) + 1
    profile.save()
    messages.success(request, "Shikoyatingiz qabul qilindi!")
    return redirect('post:uprof', id=id)


def feedback_users(request, id):
    listing = get_object_or_404(AccountListing, id=id)
    # Ijobiy fikrlar
    liked_users = Ijobiy.objects.filter(rec=listing)

    # Salbiy fikrlar
    reported_users = Salbiy.objects.filter(rec=listing)

    # UserComment izohlari
    comments = UserComment.objects.filter(
        receiver=listing,
        is_active=True
    ).order_by('-created_at')

    context = {
        'listing': listing,
        'liked_users': liked_users,
        'reported_users': reported_users,
        'comments': comments,
    }
    return render(request, 'market/feedback.html', context)


# @login_required
# def chat_view(request, user_id, post_id=None):
#     other_user = get_object_or_404(User, id=user_id)
#     me = request.user
#     if other_user == request.user:
#         return redirect("acc:profile")
#     ps = get_object_or_404(AccountListing, user=other_user)
#     msss = Message.objects.filter(rec=request.user, user=other_user)
#     for i in msss:
#         i.is_view = True
#         i.save()
#     # Chatdagi barcha xabarlarni olish
#     messages = Message.objects.filter(
#         user__in=[request.user, other_user],
#         rec__in=[request.user, other_user]
#     ).order_by("created")
#
#     # O‘qilmagan xabarlarni o‘qilgan qilish
#     messages.filter(rec=request.user, is_view=False).update(is_view=True)
#
#     # Agar elon orqali kirilgan bo‘lsa
#     post = None
#     if post_id:
#         post = get_object_or_404(Post, id=post_id)
#
#     if request.method == "POST":
#         msg = Message.objects.create(
#             user=request.user,
#             rec=other_user,
#             mes=request.POST.get("mes"),
#             post_id=post_id if post_id else None
#         )
#         return redirect("post:chat", user_id=other_user.id)
#
#     return render(request, "market/chat.html", {
#         "me": me,
#         "msss": msss,
#         "ps": ps,
#         "other_user": other_user,
#         "messages": messages,
#         "post": post,
#     })


# @login_required
# def send_message(request, user_id):
#     r = get_object_or_404(User, id=user_id)
#     s = request.user
#     if request.method == "POST":
#         Message.objects.create(
#             user=request.user,
#             rec=r,
#             mes=request.POST.get("mes")
#         )
#         return redirect("post:chat", user_id=r.id)
#     mss = get_object_or_404(Message, user__in=(s, r), rec__in=(s, r))
#
#     ctx = {
#         "mss": mss,
#         'r': r,
#         's': s
#     }


def kategoriya_detail(request, cat_id):
    category = get_object_or_404(Game, id=cat_id)
    posts = Post.objects.filter(game=category, is_active=True).order_by('-created')
    sort = request.GET.get("sort", "new")  # default yangi postlar
    posts = Post.objects.filter(game=category, is_active=True)

    if sort == "cheap":
        posts = posts.order_by("price")
    elif sort == "expensive":
        posts = posts.order_by("-price")
    else:
        posts = posts.order_by("-created")

    title = request.GET.get("title")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")

    if title:
        posts = posts.filter(title__icontains=title)

    if min_price:
        posts = posts.filter(price__gte=min_price)

    if max_price:
        posts = posts.filter(price__lte=max_price)

    a = {}

    for post in posts:
        first_image = PostImage.objects.filter(post=post).first()
        a[post] = first_image  # faqat 1-rasmni saqlaymiz

    context = {
        'category': category,
        'posts': posts,
        'as': a,
        'sort': sort,
    }
    return render(request, 'market/kategoriya_detail.html', context)


@login_required
def my_posts(request):
    posts = (
        Post.objects
        .filter(owner=request.user)
        .prefetch_related('images')
        .order_by('-created')
    )

    context = {
        "posts": posts,
    }
    return render(request, "market/my_posts.html", context)


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, owner=request.user)

    if request.method == 'POST':
        # Asosiy maydonlarni yangilash
        post.game = request.POST.get('game')

        # Rating ni to'g'ri olish va tekshirish
        rating = request.POST.get('rating')
        if rating:  # Agar rating bo'sh bo'lmasa
            post.rating = float(rating)  # yoki int(rating) agar butun son bo'lsa
        else:
            messages.error(request, 'Rating kiritilishi shart!')
            return render(request, 'edit_post.html', {'post': post})

        # Narxni olish
        price = request.POST.get('price')
        if price:
            post.price = float(price)
        else:
            messages.error(request, 'Narx kiritilishi shart!')
            return render(request, 'edit_post.html', {'post': post})

        # Qolgan maydonlar
        post.description = request.POST.get('description', '')
        post.is_active = request.POST.get('is_active') == 'on'

        # Rasmlarni boshqarish
        keep_images = request.POST.getlist('keep_images')

        # Belgilanmagan rasmlarni o'chirish
        PostImage.objects.filter(post=post).exclude(id__in=keep_images).delete()

        # Yangi rasmlarni qo'shish
        new_images = request.FILES.getlist('new_images')
        for image in new_images[:5]:  # Ko'pi bilan 5 ta rasm
            PostImage.objects.create(post=post, image=image)

        try:
            post.save()
            messages.success(request, 'E\'lon muvaffaqiyatli tahrirlandi!')
            return redirect('post:my_posts')
        except Exception as e:
            messages.error(request, f'Xatolik yuz berdi: {e}')
            return render(request, 'market/edit_post.html', {'post': post})

    return render(request, 'market/post_edit.html', {'post': post})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, owner=request.user)
    post.is_active = False
    post.save()
    messages.success(request, 'E\'lon muvaffaqiyatli o\'chirildi!')
    return redirect('post:my_posts')


def uposts(request, id):
    user = get_object_or_404(User, id=id)
    posts = Post.objects.filter(owner=user, is_active=True).order_by('-created')
    ctx = {
        'u': user,
        'posts': posts
    }
    return render(request, 'market/uposts.html', ctx)


@login_required
def add_comment(request, user_id):
    """
    Izoh qoldirish funksiyasi
    user_id - izoh qoldirilayotgan foydalanuvchi ID
    """
    # Izoh qabul qiluvchi foydalanuvchi
    receiver = get_object_or_404(AccountListing, id=user_id)
    ac = get_object_or_404(AccountListing, user=request.user)
    # Barcha izohlarni olish (agar mavjud bo'lsa)
    coms = UserComment.objects.filter(receiver=receiver).order_by('-created_at')

    if request.method == 'POST' and ac:
        comment_text = request.POST.get('comment', '').strip()
        is_anonymous = request.POST.get('anonymous') == 'on'

        if comment_text:
            # Joriy foydalanuvchi (izoh yuboruvchi)
            try:
                sender = get_object_or_404(AccountListing, user=request.user)
            except:
                # Agar accountlisting bo'lmasa
                messages.error(request, 'Sizning profilingiz to\'liq emas, Iltimos malumotlaringizni to\'ldiring!')
                return redirect('acc:profile')

            # Izoh yaratish
            UserComment.objects.create(
                sender=sender,
                receiver=receiver,
                message=comment_text,
                is_anonymous=is_anonymous
            )
            messages.success(request, 'Izohingiz muvaffaqiyatli qoldirildi!')
        else:
            messages.error(request, 'Izoh matni bo\'sh bo\'lishi mumkin emas!')

        return redirect('post:uprof', id=user_id)
    cl = calculate_trust_score_log(receiver.like, receiver.report)
    # GET so'rovi uchun
    ctx = {
        "cl": cl,
        "coms": coms,
        "receiver": receiver
    }
    return render(request, "market/comment.html", ctx)


from django.views.decorators.csrf import csrf_exempt

# @login_required
# def edit_post(request, post_id):
#     """E'lonni tahrirlash"""
#     post = get_object_or_404(Post, id=post_id, user=request.user)
#
#     if request.method == 'POST':
#         form = PostsForm(request.POST, request.FILES, instance=post)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "E'lon muvaffaqiyatli tahrirlandi!")
#             return redirect('my_posts')
#         else:
#             messages.error(request, "Formani to'ldirishda xatolik. Iltimos, qayta tekshiring.")
#     else:
#         form = PostsForm(instance=post)
#
#     context = {
#         'post': post,
#         'form': form
#     }
#     return render(request, 'edit_post.html', context)
