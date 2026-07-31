from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import Book, Loan


class LibraryFlowTests(TestCase):
    def test_book_can_be_lent_and_returned(self):
        response = self.client.post(reverse('add_book'), {'title': 'Kindred', 'author': 'Octavia E. Butler'})
        self.assertRedirects(response, reverse('dashboard'))
        book = Book.objects.get(title='Kindred')

        response = self.client.post(reverse('lend_book', args=[book.id]), {
            'borrower_name': 'Aisha',
            'borrowed_at': date.today().isoformat(),
        })
        self.assertRedirects(response, reverse('dashboard'))
        loan = Loan.objects.get(book=book)
        self.assertFalse(book.is_available)

        response = self.client.post(reverse('return_book', args=[loan.id]))
        self.assertRedirects(response, reverse('dashboard'))
        loan.refresh_from_db()
        self.assertEqual(loan.returned_at, date.today())
