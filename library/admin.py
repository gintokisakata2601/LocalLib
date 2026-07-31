from django.contrib import admin
from .models import Book, Loan



@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at')
    search_fields = ('title', 'author')


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('book', 'borrower_name', 'borrowed_at', 'returned_at')
    list_filter = ('returned_at',)
    search_fields = ('book__title', 'borrower_name')
