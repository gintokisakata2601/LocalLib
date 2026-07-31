from datetime import date

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Exists, OuterRef, Q, Subquery
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm, LoanForm
from .models import Book, Loan


def dashboard(request):
    query = request.GET.get('q', '').strip()
    active_loan_for_book = Loan.objects.filter(book=OuterRef('pk'), returned_at__isnull=True)
    books = Book.objects.annotate(
        active_loan_id=Subquery(active_loan_for_book.values('pk')[:1]),
        active_borrower_name=Subquery(active_loan_for_book.values('borrower_name')[:1]),
        active_borrowed_at=Subquery(active_loan_for_book.values('borrowed_at')[:1]),
    )
    if query:
        books = books.filter(
            Q(title__icontains=query)
            | Q(author__icontains=query)
            | Exists(Loan.objects.filter(book=OuterRef('pk'), borrower_name__icontains=query))
        )

    active_loans = Loan.objects.filter(returned_at__isnull=True).select_related('book')
    paginator = Paginator(books, 50)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj,
        'active_loans': active_loans[:8],
        'search_query': query,
        'total_books': Book.objects.count(),
        'borrowed_count': active_loans.count(),
        'available_count': Book.objects.filter(~Exists(active_loan_for_book)).count(),
    }
    return render(request, 'library/dashboard.html', context)


def add_book(request):
    form = BookForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Book added to your library.')
        return redirect('dashboard')
    return render(request, 'library/book_form.html', {'form': form})


def lend_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    if book.active_loan:
        messages.error(request, 'This book is already marked as borrowed.')
        return redirect('dashboard')

    form = LoanForm(request.POST or None, initial={'borrowed_at': date.today()})
    if request.method == 'POST':
        if form.is_valid():
            loan = form.save(commit=False)
            loan.book = book
            try:
                loan.save()
            except IntegrityError:
                messages.error(request, 'This book was just marked as borrowed in another window.')
                return redirect('dashboard')
            messages.success(request, f'{book.title} is now marked as borrowed.')
            return redirect('dashboard')
    return render(request, 'library/lend_form.html', {'book': book, 'form': form})


def return_book(request, loan_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    loan = get_object_or_404(Loan, pk=loan_id, returned_at__isnull=True)
    loan.returned_at = date.today()
    loan.save(update_fields=['returned_at'])
    messages.success(request, f'{loan.book.title} is available again.')
    return redirect('dashboard')
