from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

from .models import Profile


class RegisterForm(UserCreationForm):
    """Регистрация. Пароль проходит валидаторы и сохраняется только в виде хеша."""
    email = forms.EmailField(label="E-mail", required=True)
    phone = forms.CharField(label="Телефон", max_length=20, required=False,
                            validators=[RegexValidator(r"^\+?[0-9\s\-()]{6,20}$", "Некорректный номер телефона")])

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с таким e-mail уже существует.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)   # set_password() хеширует пароль
        if commit:
            Profile.objects.create(user=user, phone=self.cleaned_data.get("phone", ""))
        return user
