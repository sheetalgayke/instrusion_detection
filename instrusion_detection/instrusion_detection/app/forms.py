# from django import forms
# from .models import UploadedFile

# class UploadFileForm(forms.ModelForm):
#     class Meta:
#         model = UploadedFile
#         fields = ['file_name', 'file']
from django import forms

class SecurityVerificationForm(forms.Form):
    # The security question will be displayed but not included in the form fields.
    security_answer = forms.CharField(label="Enter Your Favorite Color", widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label="Enter Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))

