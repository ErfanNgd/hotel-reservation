from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(
                choices=[
                    (1, '1 - Very Poor'),
                    (2, '2 - Poor'),
                    (3, '3 - Average'),
                    (4, '4 - Good'),
                    (5, '5 - Excellent'),
                ]
            ),
            'comment': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Share your experience...'
            }),
        }
