from django import forms

from .models import Book, Loan


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ('title', 'author')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. The Midnight Library', 'autofocus': True}),
            'author': forms.TextInput(attrs={'placeholder': 'e.g. Matt Haig'}),
        }


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ('borrower_name', 'borrowed_at', 'notes')
        widgets = {
            'borrower_name': forms.TextInput(attrs={'placeholder': 'Borrower’s name', 'autofocus': True}),
            'borrowed_at': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any detail you want to remember'}),
        }
