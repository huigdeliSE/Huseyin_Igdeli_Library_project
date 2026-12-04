<<<<<<< HEAD
import book_system
import member_system
from datetime import datetime, timedelta
class Loan:
    DAILY_FINE_RATE = 2.0

    def __init__(self, loan, book: book_system, member: member_system, loan_date=None, due_days=14):
        self.loan = loan
        self.book = book
        self.member = member
        self.loan_date = loan_date or datetime.now()
        self.due_date = self.loan_date + timedelta(days=due_days)
        self.return_date = None
    def calculate_fine(self, current_date= None):
        check_date = self.return_date or current_date or datetime.now()
        if check_date > self.due_date:
            overdue_days = (check_date - self.due_date).days
            return overdue_days * self.DAILY_FINE_RATE
        return 0.0
    def to_dict(self):
        return {"loan": self.loan, "book": self.book, "member": self.member, "loan_date": self.loan_date.strftime("%Y-%m-%d"), "due_date": self.due_date.strftime("%Y-%m-%d"), "return_date": self.return_date.strftime("%Y-%m-%d") if self.return_date else None}    

=======
import book_system
import member_system
class Loan:
    def __init__(self, loan, book: book_system, member: member_system):
        self.loan = loan
        self.book = book
        self.member = member  
>>>>>>> ba0fccd0bb2e1270492e0fbf0238f28b11ac5e8e
