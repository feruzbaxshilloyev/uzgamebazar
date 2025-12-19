from django import forms
from .models import Post, PostImage


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['rating', 'game', 'price', 'description']


class PostImageForm(forms.ModelForm):
    image = forms.ImageField(
        widget=forms.FileInput()
    )

    class Meta:
        model = PostImage
        fields = ['image']


# class PostsForm(forms.ModelForm):
#     class Meta:
#         model = Post
#         fields = ['game', 'rating', 'price', 'description', 'is_active']
#         widgets = {
#             'game': forms.TextInput(attrs={
#                 'class': 'form-input',
#                 'placeholder': 'O\'yin nomi'
#             }),
#             'rating': forms.NumberInput(attrs={
#                 'class': 'form-input',
#                 'min': 0,
#                 'max': 10,
#                 'step': 0.1
#             }),
#             'price': forms.NumberInput(attrs={
#                 'class': 'form-input',
#                 'placeholder': 'Narx'
#             }),
#             'description': forms.Textarea(attrs={
#                 'class': 'form-textarea',
#                 'placeholder': 'Tavsif',
#                 'rows': 4
#             }),
#             'is_active': forms.CheckboxInput(attrs={
#                 'class': 'form-checkbox'
#             })
#         }
#
#     # Rasm qo'shish uchun maydon (agar modelda mavjud bo'lsa)
#     images = forms.ImageField(
#         required=False,
#         widget=forms.ClearableFileInput(attrs={
#             'multiple': True,
#             'class': 'form-input'
#         })
#     )
