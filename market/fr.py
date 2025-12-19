# forms.py
from django import forms
from .models import Message, Post
from django.contrib.auth import get_user_model
import mimetypes

User = get_user_model()


class MessageForm(forms.ModelForm):
    """Asosiy xabar yuborish formasi"""

    class Meta:
        model = Message
        fields = ['mes', 'image', 'post', 'is_reply', 'reply']
        widgets = {
            'mes': forms.Textarea(attrs={
                'rows': 1,
                'placeholder': 'Xabar yozing...',
                'class': 'message-input',
                'id': 'message-input',
                'oninput': 'autoResize(this)',
            }),
            'image': forms.FileInput(attrs={
                'class': 'file-input',
                'accept': 'image/*',
                'style': 'display: none;',
                'id': 'image-input'
            }),
            'post': forms.HiddenInput(),
            'is_reply': forms.HiddenInput(),
            'reply': forms.HiddenInput(),
        }
        labels = {
            'mes': '',
            'image': ''
        }

    def __init__(self, *args, **kwargs):
        self.sender = kwargs.pop('sender', None)
        self.receiver = kwargs.pop('receiver', None)
        super().__init__(*args, **kwargs)

        # Agar sender va receiver berilgan bo'lsa
        if self.sender:
            self.fields['user'].initial = self.sender
            self.fields['user'].widget = forms.HiddenInput()

        if self.receiver:
            self.fields['rec'].initial = self.receiver
            self.fields['rec'].widget = forms.HiddenInput()

    def clean(self):
        """Formani to'liq tekshirish"""
        cleaned_data = super().clean()
        mes = cleaned_data.get('mes', '').strip()
        image = cleaned_data.get('image')

        # Xabar yoki rasm bo'lishi kerak
        if not mes and not image:
            raise forms.ValidationError("Xabar matni yoki rasm bo'lishi kerak")

        # Rasm tekshirish
        if image:
            # Fayl hajmi (maksimum 5MB)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Rasm hajmi 5MB dan oshmasligi kerak")

            # Fayl turi
            mime_type, _ = mimetypes.guess_type(image.name)
            if not mime_type or not mime_type.startswith('image/'):
                raise forms.ValidationError("Faqat rasm fayllari yuklash mumkin")

            # Rasm flagini o'rnatish
            cleaned_data['is_image'] = True

        # Reply tekshirish
        reply_id = cleaned_data.get('reply')
        if reply_id:
            cleaned_data['is_reply'] = True
            # Reply mavjudligini tekshirish
            try:
                Message.objects.get(id=reply_id)
            except Message.DoesNotExist:
                raise forms.ValidationError("Javob berilayotgan xabar topilmadi")

        return cleaned_data


class EditMessageForm(forms.ModelForm):
    """Xabarni tahrirlash uchun forma"""

    class Meta:
        model = Message
        fields = ['mes']
        widgets = {
            'mes': forms.Textarea(attrs={
                'rows': 3,
                'class': 'edit-input',
                'id': 'edit-input',
                'style': 'width: 100%; background: transparent; border: none; color: white;'
            })
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_mes(self):
        """Tahrirlangan xabarni tekshirish"""
        mes = self.cleaned_data.get('mes', '').strip()

        if not mes:
            raise forms.ValidationError("Xabar bo'sh bo'lishi mumkin emas")

        if len(mes) > 5000:
            raise forms.ValidationError("Xabar juda uzun (maksimum 5000 belgi)")

        return mes

    def save(self, commit=True):
        """Saqlashda is_update ni True qilish"""
        message = super().save(commit=False)
        message.is_update = True

        if commit:
            message.save()

        return message


class ReplyMessageForm(forms.Form):
    """Xabarga javob berish formasi"""
    mes = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 1,
            'placeholder': 'Javob yozing...',
            'class': 'reply-input',
            'id': 'reply-input'
        }),
        label='',
        max_length=5000
    )

    reply_to = forms.IntegerField(widget=forms.HiddenInput())

    def __init__(self, *args, **kwargs):
        self.sender = kwargs.pop('sender', None)
        self.receiver = kwargs.pop('receiver', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        mes = cleaned_data.get('mes', '').strip()
        reply_to = cleaned_data.get('reply_to')

        if not mes:
            raise forms.ValidationError("Javob matni bo'sh bo'lishi mumkin emas")

        # Javob berilayotgan xabarni tekshirish
        if reply_to:
            try:
                Message.objects.get(id=reply_to)
            except Message.DoesNotExist:
                raise forms.ValidationError("Javob berilayotgan xabar topilmadi")

        return cleaned_data


class ImageMessageForm(forms.ModelForm):
    """Faqat rasm yuborish uchun forma"""

    class Meta:
        model = Message
        fields = ['image']
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'image-upload-input',
                'accept': 'image/*',
                'multiple': False
            })
        }
        labels = {'image': ''}

    def __init__(self, *args, **kwargs):
        self.sender = kwargs.pop('sender', None)
        self.receiver = kwargs.pop('receiver', None)
        super().__init__(*args, **kwargs)

    def clean_image(self):
        image = self.cleaned_data.get('image')

        if not image:
            raise forms.ValidationError("Rasm tanlanishi kerak")

        # Fayl hajmi (maksimum 5MB)
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Rasm hajmi 5MB dan oshmasligi kerak")

        # Fayl turi
        mime_type, _ = mimetypes.guess_type(image.name)
        if not mime_type or not mime_type.startswith('image/'):
            raise forms.ValidationError("Faqat rasm fayllari yuklash mumkin")

        return image


class ChatForm(forms.Form):
    """Chat sahifasi uchun asosiy forma (AJAX uchun)"""
    mes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 1,
            'placeholder': 'Xabar yozing...',
            'class': 'chat-input',
            'id': 'chat-input',
            'oninput': 'autoResize(this)'
        }),
        label='',
        max_length=5000
    )

    image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'chat-image-input',
            'accept': 'image/*',
            'id': 'chat-image-input'
        })
    )

    def __init__(self, *args, **kwargs):
        self.receiver_id = kwargs.pop('receiver_id', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        mes = cleaned_data.get('mes', '').strip()
        image = cleaned_data.get('image')

        # Xabar yoki rasm bo'lishi kerak
        if not mes and not image:
            raise forms.ValidationError("Xabar matni yoki rasm bo'lishi kerak")

        # Rasm tekshirish
        if image:
            # Fayl hajmi (maksimum 5MB)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Rasm hajmi 5MB dan oshmasligi kerak")

            # Fayl turi
            mime_type, _ = mimetypes.guess_type(image.name)
            if not mime_type or not mime_type.startswith('image/'):
                raise forms.ValidationError("Faqat rasm fayllari yuklash mumkin")

        return cleaned_data


class PostMessageForm(forms.Form):
    """Post haqida xabar yuborish uchun forma"""
    mes = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 1,
            'placeholder': 'Post haqida izoh yozing...',
            'class': 'post-message-input'
        }),
        label='',
        max_length=1000
    )

    post_id = forms.IntegerField(widget=forms.HiddenInput())

    def __init__(self, *args, **kwargs):
        self.sender = kwargs.pop('sender', None)
        self.receiver = kwargs.pop('receiver', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        mes = cleaned_data.get('mes', '').strip()
        post_id = cleaned_data.get('post_id')

        if not mes:
            raise forms.ValidationError("Xabar matni bo'sh bo'lishi mumkin emas")

        # Post mavjudligini tekshirish
        if post_id:
            try:
                Post.objects.get(id=post_id)
            except Post.DoesNotExist:
                raise forms.ValidationError("Post topilmadi")

        return cleaned_data


class SearchChatForm(forms.Form):
    """Chat qidirish uchun forma"""
    query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Xabarlar orasidan qidirish...',
            'class': 'search-chat-input',
            'autocomplete': 'off'
        }),
        label='',
        max_length=100
    )

    search_type = forms.ChoiceField(
        choices=[
            ('all', 'Barcha xabarlar'),
            ('text', 'Faqat matnli'),
            ('images', 'Faqat rasmlar'),
            ('posts', 'Postlar bilan')
        ],
        initial='all',
        widget=forms.RadioSelect(attrs={
            'class': 'search-type-radio'
        })
    )


# Widget uchun qo'shimcha forma
class MessageWidgetForm(forms.ModelForm):
    """Widget yoki modal uchun xabar formasi"""

    class Meta:
        model = Message
        fields = ['mes', 'image']
        widgets = {
            'mes': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Xabar yozing...',
                'class': 'widget-message-input',
                'style': 'resize: none;'
            }),
            'image': forms.FileInput(attrs={
                'class': 'widget-image-input',
                'accept': 'image/*',
                'style': 'display: none;'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Fayl yuklash uchun yordamchi matn
        self.fields['image'].help_text = "Rasm yuklash uchun bosing (maks. 5MB)"