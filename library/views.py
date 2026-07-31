from datetime import date

from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .models import Book, Loan


def dashboard(request):
    query = request.GET.get('q', '').strip()
    books = Book.objects.prefetch_related('loans')
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query) | Q(loans__borrower_name__icontains=query)).distinct()

    active_loans = Loan.objects.filter(returned_at__isnull=True).select_related('book').order_by('-borrowed_at')
    context = {
        'books': books,
        'active_loans': active_loans,
        'search_query': query,
        'total_books': Book.objects.count(),
        'borrowed_count': active_loans.count(),
        'available_count': Book.objects.annotate(active=Count('loans', filter=Q(loans__returned_at__isnull=True))).filter(active=0).count(),
    }
    return render(request, 'library/dashboard.html', context)


def add_book(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        author = request.POST.get('author', '').strip()
        if title and author:
            Book.objects.create(title=title, author=author)
            messages.success(request, 'Book added to your library.')
            return redirect('dashboard')
        messages.error(request, 'Please enter both a book title and author.')
    return render(request, 'library/book_form.html')


def lend_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    if request.method == 'POST':
        if book.active_loan:
            messages.error(request, 'This book is already marked as borrowed.')
            return redirect('dashboard')
        borrower = request.POST.get('borrower_name', '').strip()
        borrowed_at = request.POST.get('borrowed_at') or date.today().isoformat()
        notes = request.POST.get('notes', '').strip()
        if borrower:
            Loan.objects.create(book=book, borrower_name=borrower, borrowed_at=borrowed_at, notes=notes)
            messages.success(request, f'{book.title} is now marked as borrowed.')
            return redirect('dashboard')
        messages.error(request, 'Please enter the borrower’s name.')
    return render(request, 'library/lend_form.html', {'book': book, 'today': date.today().isoformat()})


def return_book(request, loan_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    loan = get_object_or_404(Loan, pk=loan_id, returned_at__isnull=True)
    loan.returned_at = date.today()
    loan.save(update_fields=['returned_at'])
    messages.success(request, f'{loan.book.title} is available again.')
    return redirect('dashboard')
