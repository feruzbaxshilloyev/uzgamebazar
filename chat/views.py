from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Q, Max, Count
from django.core.paginator import Paginator
import json

from accounts.models import AccountListing
from market.models import User, Post
from .models import Message
from django.db.models.functions import TruncDate


@login_required
def chat_list(request):
    """Foydalanuvchining barcha suhbatlari ro'yxati"""
    # Barcha foydalanuvchilar bilan suhbatlar (kim bilan suhbat qilgan)

    # 1. Barcha yuborilgan va qabul qilingan xabarlardan foydalanuvchilarni olish
    sent_users = User.objects.filter(
        receiver__user=request.user
    ).distinct()

    received_users = User.objects.filter(
        sender__rec=request.user
    ).distinct()

    # 2. Barcha suhbatchilar (unique)
    all_chat_users = (sent_users | received_users).distinct()
    if request.user.username == 'admin' or request.user.username == 'gamebazar':
        all_chat_users = User.objects.filter().distinct()

    # 3. Har bir suhbatchi uchun ma'lumotlar
    chats = []
    for user in all_chat_users:
        # So'nggi xabar
        last_message = Message.objects.filter(
            (Q(user=request.user) & Q(rec=user)) |
            (Q(user=user) & Q(rec=request.user))
        ).order_by('-created').first()

        # O'qilmagan xabarlar soni
        unread_count = Message.objects.filter(
            user=user,
            rec=request.user,
            is_view=False
        ).count()

        # Profil rasmi (agar bor bo'lsa)
        try:
            profile = AccountListing.objects.get(user=user)
            profile_image = profile.image.url if profile.image else None
        except:
            profile_image = None

        chats.append({
            'user': user,
            'last_message': last_message,
            'unread_count': unread_count,
            'profile_image': profile_image
        })

    # 4. So'nggi xabar vaqti bo'yicha saralash
    chats.sort(
        key=lambda x: x['last_message'].created if x['last_message'] else timezone.make_aware(timezone.datetime.min),
        reverse=True)

    context = {
        'chats': chats,
        'active_chats_count': len(chats)
    }

    return render(request, 'chat/chat_list.html', context)


@login_required
def chat_detail(request, user_id):
    """Ikki foydalanuvchi o'rtasidagi suhbat"""
    other_user = get_object_or_404(User, id=user_id)

    # Faqat o'zaro suhbatlar
    messages = Message.objects.filter(
        (Q(user=request.user) & Q(rec=other_user)) |
        (Q(user=other_user) & Q(rec=request.user))
    ).order_by('created')

    # O'qilmagan xabarlarni o'qilgan deb belgilash
    unread_messages = Message.objects.filter(
        user=other_user,
        rec=request.user,
        is_view=False
    )

    for msg in unread_messages:
        msg.is_view = True
        msg.save()

    # Vaqtni aniqlash
    today = timezone.now().date()
    yesterday = today - timezone.timedelta(days=1)

    # So'nggi xabar ID
    last_message_id = messages.last().id if messages.exists() else 0

    # Profil rasmi
    try:
        profile = AccountListing.objects.get(user=other_user)
    except:
        profile = None

    context = {
        'other_user': other_user,
        'messages': messages,
        'today': today,
        'yesterday': yesterday,
        'profile': profile,
        'last_message_id': last_message_id,
    }

    return render(request, 'chat/chat.html', context)


@login_required
@require_POST
def send_message(request):
    """Xabar yuborish"""
    try:
        receiver_id = request.POST.get('receiver_id')
        mes = request.POST.get('mes', '').strip()
        image = request.FILES.get('image')

        if not receiver_id:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Qabul qiluvchi topilmadi'})
            messages.error(request, 'Qabul qiluvchi topilmadi')
            return redirect('chat:chat_list')

        receiver = get_object_or_404(User, id=receiver_id)

        # O'ziga xabar yuborishni taqiqlash
        if receiver == request.user:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'O\'zingizga xabar yuborolmaysiz'})
            messages.error(request, 'O\'zingizga xabar yuborolmaysiz')
            return redirect('chat:chat_detail', user_id=receiver_id)

        # Xabarni yaratish
        message = Message.objects.create(
            user=request.user,
            rec=receiver,
            mes=mes if mes else ''
        )

        # Agar rasm bo'lsa
        if image:
            message.image = image
            message.is_image = True
            message.save()

        # Agar AJAX so'rov bo'lsa, JSON qaytar
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message_id': message.id,
                'user_id': message.user.id,
                'username': message.user.username,
                'mes': message.mes,
                'is_image': message.is_image,
                'image_url': message.image.url if message.image else None,
                'created': message.created.strftime('%H:%M'),
                'is_update': message.is_update,
                'is_view': message.is_view
            })
        else:
            print(11)

            # Oddiy form submit bo'lsa, chat detail sahifasiga qaytish
            messages.success(request, 'Xabar yuborildi!')
            return redirect('chat:chat_detail', user_id=receiver_id)

    except Exception as e:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'error': str(e)})
        messages.error(request, f'Xatolik yuz berdi: {str(e)}')
        return redirect('chat:chat_list')


@login_required
@csrf_exempt
@require_POST
def edit_message(request, message_id):
    """Xabarni tahrirlash"""
    try:
        message = get_object_or_404(Message, id=message_id)

        # Faqat xabar muallifi tahrirlashi mumkin
        if message.user != request.user:
            return JsonResponse({'success': False, 'error': 'Ruxsat yo\'q'})

        # Faqat matnli xabarlarni tahrirlash mumkin
        if message.is_image:
            return JsonResponse({'success': False, 'error': 'Rasmli xabarlarni tahrirlash mumkin emas'})

        data = json.loads(request.body)
        new_text = data.get('text', '').strip()

        if not new_text:
            return JsonResponse({'success': False, 'error': 'Xabar matni bo\'sh bo\'lishi mumkin emas'})

        # Xabarni yangilash
        message.mes = new_text
        message.is_update = True
        message.save()

        return JsonResponse({
            'success': True,
            'message': 'Xabar tahrirlandi',
            'new_text': new_text
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@require_POST
def delete_message(request, message_id):
    """Xabarni o'chirish"""
    try:
        message = get_object_or_404(Message, id=message_id)

        # Faqat xabar muallifi o'chirishi mumkin
        if message.user != request.user:
            return JsonResponse({'success': False, 'error': 'Ruxsat yo\'q'})

        # Xabarni o'chirish
        message.delete()

        return JsonResponse({
            'success': True,
            'message': 'Xabar o\'chirildi'
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def get_new_messages(request, user_id, last_message_id):
    """Yangi xabarlarni olish"""
    try:
        other_user = get_object_or_404(User, id=user_id)

        # So'nggi xabardan keyingi yangi xabarlar
        new_messages = Message.objects.filter(
            (Q(user=other_user) & Q(rec=request.user)) |
            (Q(user=request.user) & Q(rec=other_user)),
            id__gt=last_message_id
        ).order_by('created')

        # Xabarlarni JSON formatida qaytarish
        messages_data = []
        for msg in new_messages:
            messages_data.append({
                'id': msg.id,
                'user_id': msg.user.id,
                'username': msg.user.username,
                'mes': msg.mes,
                'is_image': msg.is_image,
                'image_url': msg.image.url if msg.image else None,
                'created': msg.created.strftime('%H:%M'),
                'is_update': msg.is_update,
                'is_view': msg.is_view
            })

        return JsonResponse({
            'success': True,
            'messages': messages_data,
            'count': len(messages_data)
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def get_unread_count(request, user_id):
    """Foydalanuvchi bilan o'qilmagan xabarlar soni"""
    try:
        other_user = get_object_or_404(User, id=user_id)

        unread_count = Message.objects.filter(
            user=other_user,
            rec=request.user,
            is_view=False
        ).count()

        return JsonResponse({
            'success': True,
            'unread_count': unread_count
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
@require_POST
def mark_all_chats_read(request):
    """Barcha suhbatlardagi xabarlarni o'qilgan deb belgilash"""
    try:
        # Barcha o'qilmagan xabarlarni o'qilgan deb belgilash
        updated = Message.objects.filter(
            rec=request.user,
            is_view=False
        ).update(is_view=True)

        return JsonResponse({
            'success': True,
            'updated_count': updated
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def search_chats(request):
    """Suhbatlarni qidirish"""
    query = request.GET.get('q', '').strip()

    if query:
        # Foydalanuvchi nomi bo'yicha qidirish
        users = User.objects.filter(
            username__icontains=query
        ).exclude(id=request.user.id)

        # Har bir foydalanuvchi uchun suhbat ma'lumotlari
        chats = []
        for user in users:
            last_message = Message.objects.filter(
                (Q(user=request.user) & Q(rec=user)) |
                (Q(user=user) & Q(rec=request.user))
            ).order_by('-created').first()

            unread_count = Message.objects.filter(
                user=user,
                rec=request.user,
                is_view=False
            ).count()

            chats.append({
                'user': user,
                'last_message': last_message,
                'unread_count': unread_count
            })
    else:
        chats = []

    context = {
        'chats': chats,
        'query': query,
        'results_count': len(chats)
    }

    return render(request, 'chat/search_results.html', context)
