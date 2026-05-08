from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class CustomUserCreationForm(UserCreationForm):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    gender = forms.ChoiceField(choices=GENDER_CHOICES, required=True)
    age = forms.IntegerField(min_value=13, max_value=120, required=True)
    profile_picture = forms.ImageField(
        required=False, 
        widget=forms.FileInput(attrs={'accept': 'image/*'}),
        help_text='Take a photo or upload from your gallery.'
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username')
        labels = {
            'username': 'ID Name',
        }
        help_texts = {
            'username': 'Set your own ID or use the suggestion.',
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data.get('first_name')
        user.last_name = self.cleaned_data.get('last_name')
        if commit:
            user.save()
            profile = user.profile
            profile.gender = self.cleaned_data.get('gender')
            profile.age = self.cleaned_data.get('age')
            
            # Handle profile picture
            pic = self.cleaned_data.get('profile_picture')
            if pic:
                profile.profile_picture = pic
            else:
                # Assign default based on gender
                gender = profile.gender
                if gender == 'M':
                    profile.profile_picture.name = 'profile_pics/default_male.svg'
                elif gender == 'F':
                    profile.profile_picture.name = 'profile_pics/default_female.svg'
                else:
                    profile.profile_picture.name = 'profile_pics/default_other.svg'
            profile.save()
        return user
