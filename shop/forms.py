from django import forms

from .models import ServiceRequest


class RequestForm(forms.ModelForm):
    """Форма заявки. Автомобиль/услугу и пользователя подставляет view, а не клиент."""

    class Meta:
        model = ServiceRequest
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4, "placeholder": "Удобное время, телефон, пожелания"})}
