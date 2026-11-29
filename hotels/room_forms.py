
from django import forms
from .models import RoomType, Amenity, RoomTypeAmenity


class RoomTypeForm(forms.ModelForm):
    amenities = forms.ModelMultipleChoiceField(
        queryset=Amenity.objects.order_by('name'),
        required=False,
        widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = RoomType
        fields = [
            'title',
            'capacity',
            'price_per_night',
            'total_count',
            'description',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def save_amenities(self, room_type):
        RoomTypeAmenity.objects.filter(room_type=room_type).delete()

        RoomTypeAmenity.objects.bulk_create([
            RoomTypeAmenity(
                room_type=room_type,
                amenity=amenity
            )
            for amenity in self.cleaned_data['amenities']
        ])
