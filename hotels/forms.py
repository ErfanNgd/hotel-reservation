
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




from django import forms
from django.utils import timezone


class HotelSearchForm(forms.Form):
    city = forms.CharField(
        max_length=100,
        label='Destination City'
    )

    check_in = forms.DateField(
        label='Check-in Date',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    check_out = forms.DateField(
        label='Check-out Date',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    guests_count = forms.IntegerField(
        min_value=1,
        initial=1,
        label='Number of Guests'
    )

    rooms_count = forms.IntegerField(
        min_value=1,
        initial=1,
        label='Number of Rooms'
    )

    def clean_check_in(self):
        check_in = self.cleaned_data['check_in']

        if check_in < timezone.localdate():
            raise forms.ValidationError(
                'Check-in date cannot be in the past.'
            )

        return check_in

    def clean(self):
        cleaned_data = super().clean()

        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')

        if check_in and check_out and check_out <= check_in:
            self.add_error(
                'check_out',
                'Check-out must be after check-in.'
            )

        return cleaned_data
