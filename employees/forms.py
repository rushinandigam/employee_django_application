from django import forms

from .models import Employee


class EmployeeForm(forms.ModelForm):
    """A ModelForm derives its fields straight from the Employee model.

    Django handles validation (required fields, email format, unique checks,
    valid image files) for free. We only customize the widgets so each input
    gets Bootstrap's `form-control` styling and date pickers behave nicely.
    """

    class Meta:
        model = Employee
        # The fields the user is allowed to edit (we exclude auto timestamps).
        fields = [
            'employee_id', 'first_name', 'last_name', 'email', 'phone',
            'department', 'designation', 'salary', 'joining_date', 'profile_picture',
        ]
        # Widgets control the HTML rendered for each field.
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'EMP001'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            # type='date' renders the browser's native date picker.
            'joining_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'
            ),
            'profile_picture': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure an existing date value pre-fills the <input type="date"> on edit.
        self.fields['joining_date'].input_formats = ['%Y-%m-%d']
