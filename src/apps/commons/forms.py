from django import forms
from .models import Vendor, Country, OperatingSystem


class VendorForm(forms.ModelForm):
    class Meta:
        model = Vendor
        fields = [
            'name',
            'country'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.Select(attrs={'class': 'form-control'}),
        }
        
        
class CountryForm(forms.ModelForm):
    class Meta:
        model = Country
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}


class OperatingSystemForm(forms.ModelForm):
    class Meta:
        model = OperatingSystem
        fields = ['name']
        widgets = {'name': forms.TextInput(attrs={'class': 'form-control'})}
