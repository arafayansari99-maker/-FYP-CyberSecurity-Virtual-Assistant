from django import forms
from .models import EncryptedFile

class FileUploadForm(forms.ModelForm):
    key = forms.CharField(widget=forms.PasswordInput, label="Encryption Key")

    class Meta:
        model = EncryptedFile
        fields = ['file', 'key']
