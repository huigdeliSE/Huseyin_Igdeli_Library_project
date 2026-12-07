import book_system
import member_system
from datetime import datetime, timedelta
from decimal import Decimal
from book_system import Book
from member_system import Member
from common import  InvalidInputError, Money
class Loan:

    def __init__(self, loan: int, book: Book, member: Member, daily_rate: Money, loan_date=None, due_days=14):
        self.loan = loan
        self.book = book
        self.member = member
        self.daily_rate = daily_rate
        self.loan_date = loan_date or datetime.now()
        self.due_date = self.loan_date + timedelta(days=due_days)
        self.return_date = None
        if due_days <= 0:
            raise InvalidInputError("Due days must be positive.")
    def calculate_fine(self, current_date= None) -> Money:
        """Domain Computation Algorithm:
        - Rate Period: Daily fine rate (configured via external reference JSON).
        - Formula:
            Overdue_Days = max(0, (Check_Date - Due_Date).days)
            Gross_Fine = Overdue_Days * Daily_Rate
            Discount = Gross_Fine * Member.get_fine_discount_rate()  # Polymorphic call
            Net_Fine = Gross_Fine - Discount
        - Rounding: 2 decimal places (HALF_EVEN via Decimal.quantize in Money.__mul__)."""

        check_date = self.return_date or current_date or datetime.now()
        if check_date > self.due_date:
            overdue_days = (check_date - self.due_date).days
            gross_fine = self.daily_rate * overdue_days
            discount = gross_fine * self.member.get_fine_discount_rate()
            return gross_fine - discount
        return Money(Decimal("0.00"), self.daily_rate.currency)
            
            
    def to_dict(self):
        return {"loan": self.loan,
                 "book": self.book.book,
                   "member": self.member.member,
                   "daily_rate": str(self.daily_rate.amount),
                   "currency": self.daily_rate.currency,
                     "loan_date": self.loan_date.isoformat(),
                       "due_date": self.due_date.isoformat(),
                         "return_date": self.return_date.isoformat() if self.return_date else None}    

