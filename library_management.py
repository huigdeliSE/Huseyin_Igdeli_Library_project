<<<<<<< HEAD
import loan_system
from book_system import Author
import member_system
from datetime import datetime, timedelta
class Library:
    def __init__(self):
        self.books = {}
        self.members = {}
        self.loans = []
        self.loan_counter = 1
    def add_book(self, book):
        self.books[book.book] = book 
    def register_member(self, member):
        self.members[member.member] = member   
    def borrow_book(self, member, book, loan_date=None):
        if member not in self.members:
            return False, "Üye Bulunamadı."
        if book not in self.books:
            return False, "Kitap Bulunamadı."

        book = self.books[book]
        member = self.members[member]

        if book.is_borrowed:
            return False, f"'{book.title}' şu anda başka bir üyede ödünçte."

        book.is_borrowed = True
        book.borrow_count += 1
        member.borrowed_books.append(book)
        member.borrow_history.append(book)

        loan = loan(self.loan_counter, book, member, loan_date=loan_date)
        self.loan_counter += 1
        self.loans.append(loan)
        return True, f"'{book.title}', {member.name} tarafından ödünç alındı. Son teslim tarhi: {loan.due_date.strftime('%Y-%m-%d')}"
    def return_book(self, member, book, return_date=None):
        member = self.members.get(member)
        book = self.books.get(book)
        if not member or not book:
            return False,"Geçersiz üye ve kitap."
        activate_loan = next((l for l in self.loans if l.book == book and l.member == member and l.return_date is None), None)
        if not activate_loan:
            return False, "Bu kitaba ait aktif ödünç kaydı bulunamadı"
        activate_loan.return_date = return_date or datetime.now()
        book.is_borrowed = False
        member.borrowed_books.remove(book)

        fine = activate_loan.calculate_fine()
        msg = f"'{book.title}' iade edildi."
        if fine > 0:
            msg += f" Gecikme cezası: {fine:.2f} TL"
        return True, msg
    def search_books(self, query):
        q = query.lower()
        results = []
        for book in self.books.values():
            author_name = book.author.name if isinstance(book.author, Author) else book.author
            if q in book.title.lower() or q in author_name.lower() or q in book.genre.lower():
                results.append(book)
        return results
    def sort_books(self, by="popularity", reverse=True):
        if by == "popularity":
            return sorted(self.books.values(), key=lambda b: b.borrow_count, reverse=reverse)
        elif by == "pub_year":
            return sorted(self.books.values(), key=lambda b: b.pub_year, reverse=reverse)
        return list(self.books.values())

        
=======
import loan_system
import book_system
import member_system
class Library:
    def __init__(self, name, book: book_system, loan: loan_system, member: member_system):
        self.name = name
        self.Book = book
        self.Member = member
        self.loan = loan
>>>>>>> ba0fccd0bb2e1270492e0fbf0238f28b11ac5e8e
