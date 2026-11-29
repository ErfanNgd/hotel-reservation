
from django import forms
from django.utils import timezone


class ReservationForm(forms.Form):
    check_in = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Check-in Date'
    )
    check_out = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        label='Check-out Date'
    )
    rooms_count = forms.IntegerField(
        min_value=1,
        initial=1,
        label='Number of Rooms'
    )
    guests_count = forms.IntegerField(
        min_value=1,
        initial=1,
        label='Number of Guests'
    )
    discount_code = forms.CharField(
        max_length=50,
        required=False,
        label='Discount Code'
    )

    def clean_check_in(self):
        value = self.cleaned_data['check_in']
        if value < timezone.localdate():
            raise forms.ValidationError('Check-in cannot be in the past.')
        return value

    def clean(self):
        data = super().clean()
        check_in = data.get('check_in')
        check_out = data.get('check_out')

        if check_in and check_out and check_out <= check_in:
            self.add_error(
                'check_out',
                'Check-out must be after check-in.'
            )

        return data
