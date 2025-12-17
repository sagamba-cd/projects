from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()

class SignUpForm(UserCreationForm):
     """Form for registering a new user with Profile details"""
     email = forms.EmailField(required=True)
     first_name = forms.CharField(max_length=30, required=True)
     last_name = forms.CharField(max_length=30, required=True)
     telephone = forms.CharField(max_length=15, required=False) 
     location = forms.CharField(max_length=100, required=False) 
     poultry_size = forms.IntegerField(required=False, min_value=0) 
     role = forms.ChoiceField( choices=[('admin', 'Admin'), ('advisor', 'Advisor'), ('farmer', 'Farmer')], required=True )
     class Meta:
         model = User
         fields = [ 'username', 'first_name', 'last_name', 'email', 'role', 'password1', 'password2', 'telephone', 'location', 'poultry_size', ]
         # ✅ Validation for duplicate email
         def clean_email(self): 
             email = self.cleaned_data.get('email')
             if User.objects.filter(email=email).exists():
                 raise forms.ValidationError("This email is already registered.") 
             return email
         # ✅ Validation for duplicate telephone 
         def clean_telephone(self):
             telephone = self.cleaned_data.get('telephone') 
             if telephone and Profile.objects.filter(telephone=telephone).exists():
                 raise forms.ValidationError("This telephone number is already registered.")
             return telephone
     def save(self, commit=True):
        """Override save to also create Profile"""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']   # ✅ assign role to CustomUser
        if commit:
            user.save()
            Profile.objects.create(
                user=user,
                telephone=self.cleaned_data.get('telephone'),
                location=self.cleaned_data.get('location'),
                poultry_size=self.cleaned_data.get('poultry_size') or 0,
            )
        return user


class LoginForm(forms.Form):
    """Form for logging in with email + password"""
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
class CustomUserCreationForm(UserCreationForm):
     first_name = forms.CharField(max_length=30, required=True)
     last_name = forms.CharField(max_length=30, required=True) 
     class Meta(UserCreationForm.Meta):
         model = User
         fields = ("username", "first_name", "last_name", "email", "password1", "password2", "role")