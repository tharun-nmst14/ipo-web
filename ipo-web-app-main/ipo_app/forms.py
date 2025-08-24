from django import forms
from .models import IPO
from django.contrib.auth.models import User
from captcha.fields import CaptchaField


# IPO Form (Admin Side)
class IPOForm(forms.ModelForm):
    class Meta:
        model = IPO
        fields = ('__all__')
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'company_logo': forms.ClearableFileInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'open_date': forms.DateInput(attrs={'type': 'date'}),
            'close_date': forms.DateInput(attrs={'type': 'date'}),
            'listing_date': forms.DateInput(attrs={'type': 'date'}),
            'issue_size': forms.NumberInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'issue_type': forms.Select(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'status': forms.Select(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'price_band': forms.TextInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'ipo_price': forms.NumberInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'listing_gain': forms.NumberInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'listing_price': forms.NumberInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'current_market_price': forms.NumberInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'rhp_pdf': forms.ClearableFileInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
            'drhp_pdf': forms.ClearableFileInput(attrs={'class': 'w-full border border-[#D9E4FF] rounded-md px-3 py-2 text-xs text-[#8F9BB3]'}),
        }

        def clean(self):
            cleaned_data = super().clean()
            numeric_fields = ['issue_size', 'ipo_price', 'listing_price', 'current_market_price']

            for field in numeric_fields:
                value = cleaned_data.get(field)
                if value is ['', None]:
                    cleaned_data[field] = None
            return cleaned_data


#  Login Form (with Captcha)
class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput())
    captcha = CaptchaField()


#  Clean and Correct Register Form
class RegisterForm(forms.ModelForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(label="Confirm Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    captcha = CaptchaField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'captcha']

        widgets = {
             'username': forms.TextInput(attrs={'class': 'form-control'}),
         }
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user