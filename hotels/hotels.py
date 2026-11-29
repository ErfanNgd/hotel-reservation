
from django import forms
from .models import Hotel


class HotelForm(forms.ModelForm):

    class Meta:
        model = Hotel
        fields = [
            'name',
            'city',
            'address',
            'description',
            'latitude',
            'longitude',
            'star_rating',
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
