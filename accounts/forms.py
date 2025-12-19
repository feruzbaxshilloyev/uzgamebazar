from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm

from accounts.models import AccountListing


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(widget=forms.PasswordInput, label="Parol")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Parolni tasdiqlang")

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")

        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Parollar bir xil bo‘lishi kerak!")

        return cleaned_data


class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Username")
    password = forms.CharField(widget=forms.PasswordInput, label="Parol")


class AccountListingForm(forms.ModelForm):
    class Meta:
        model = AccountListing
        fields = ['name', 'soname', 'description', 'contact', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'soname': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'contact': forms.TextInput(attrs={'class': 'form-control'}),
        }


# accounts/forms.py
from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from django.core.exceptions import ValidationError
import re


class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label="Joriy parol",
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Joriy parolingizni kiriting',
            'autocomplete': 'current-password'
        }),
        strip=False,
    )

    new_password1 = forms.CharField(
        label="Yangi parol",
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Yangi parol kiriting',
            'autocomplete': 'new-password'
        }),
        strip=False,
        help_text="Parol kamida 8 belgidan iborat bo'lishi, katta va kichik harf, raqam va belgidan iborat bo'lishi kerak."
    )

    new_password2 = forms.CharField(
        label="Yangi parolni takrorlang",
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Yangi parolni qayta kiriting',
            'autocomplete': 'new-password'
        }),
        strip=False,
    )

    def clean_new_password1(self):
        password1 = self.cleaned_data.get('new_password1')

        # Minimal uzunlik
        if len(password1) < 8:
            raise ValidationError("Parol kamida 8 belgidan iborat bo'lishi kerak.")

        # Katta harf tekshirish
        if not re.search(r'[A-Z]', password1):
            raise ValidationError("Parol kamida 1 ta katta harfdan iborat bo'lishi kerak.")

        # Kichik harf tekshirish
        if not re.search(r'[a-z]', password1):
            raise ValidationError("Parol kamida 1 ta kichik harfdan iborat bo'lishi kerak.")

        # Raqam tekshirish
        if not re.search(r'\d', password1):
            raise ValidationError("Parol kamida 1 ta raqamdan iborat bo'lishi kerak.")

        # Maxsus belgi tekshirish (ixtiyoriy)
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password1):
            raise ValidationError("Parol kamida 1 ta maxsus belgidan iborat bo'lishi kerak.")

        return password1

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('new_password1')
        password2 = cleaned_data.get('new_password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError({
                'new_password2': "Ikkala parol maydoni mos kelishi kerak."
            })

        return cleaned_data
