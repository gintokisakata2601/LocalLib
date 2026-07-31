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

    def test_dashboard_paginates_large_collections(self):
        Book.objects.bulk_create(
            [Book(title=f'Book {number:05d}', author='Test Author') for number in range(51)]
        )

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].paginator.count, 51)
        self.assertEqual(len(response.context['page_obj'].object_list), 50)
        self.assertContains(response, 'page 1 of 2')

        response = self.client.get(reverse('dashboard'), {'page': 2})
        self.assertEqual(len(response.context['page_obj'].object_list), 1)

    def test_invalid_loan_date_shows_a_form_error(self):
        book = Book.objects.create(title='Kindred', author='Octavia E. Butler')

        response = self.client.post(reverse('lend_book', args=[book.id]), {
            'borrower_name': 'Aisha',
            'borrowed_at': 'not-a-date',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Loan.objects.count(), 0)
        self.assertContains(response, 'Enter a valid date.')
