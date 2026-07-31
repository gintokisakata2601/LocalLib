from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=200, db_index=True)
    author = models.CharField(max_length=160, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return f'{self.title} — {self.author}'

    @property
    def active_loan(self):
        return self.loans.filter(returned_at__isnull=True).first()

    @property
    def is_available(self):
        return self.active_loan is None


class Loan(models.Model):
    book = models.ForeignKey(Book, related_name='loans', on_delete=models.CASCADE)
    borrower_name = models.CharField(max_length=120)
    borrowed_at = models.DateField()
    returned_at = models.DateField(null=True, blank=True)
    notes = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-borrowed_at', '-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['book'],
                condition=models.Q(returned_at__isnull=True),
                name='one_active_loan_per_book',
            ),
        ]

    def __str__(self):
        return f'{self.book.title} borrowed by {self.borrower_name}'
