from django import forms
from .models import Listing

class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['title', 'description', 'starting_bid', 'image', 'image_url', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Item Title'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'placeholder': 'Describe your item thoroughly...', 'rows': 4}),
            'starting_bid': forms.NumberInput(attrs={'class': 'form-input', 'placeholder': '0.00', 'step': '0.01'}),
            'image_url': forms.URLInput(attrs={'class': 'form-input', 'placeholder': 'https://...'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
        }
