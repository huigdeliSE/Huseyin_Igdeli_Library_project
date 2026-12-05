import json
import loan_system
from book_system import Author
import member_system
from datetime import datetime, timedelta
from collections import Counter
from loan_system import Loan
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

        loan = Loan(self.loan_counter, book, member, loan_date=loan_date)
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
    def recommend_books(self, member, limit=3):
        member = self.members.get(member)
        if not member or not member.borrow_history:
            return self.sort_books(by="popularity")[:limit]
        genre_counts = Counter(b.genre for b in member.borrow_history)
        fav_genres = [g for g, _ in genre_counts.most_common()]
        recommendations = []
        read_book_ids = {b.book for b in member.borrow_history}

        for genre in fav_genres:
            genre_books = [b for b in self.books.values()
                           if b.genre == genre and b.book not in read_book_ids and not b.is_borrowed]
            genre_books.sort(key=lambda b: b.borrow_count, reverse=True)
            recommendations.extend(genre_books)
        if len(recommendations) < limit:
            remaining = [b for b in self.sort_books(by="popularity")
                        if b.book not in read_book_ids and b not in recommendations and not b.is_borrowed]
            recommendations.extend(remaining) 
        return recommendations[:limit]
    def generate_overdue_report(self, current_date=None):
        now = current_date or datetime.now()
        report = []
        for loan in self.loans:
            if loan.return_date is None and now > loan.due_date:
                fine = loan.calculate_fine(current_date=now)
                report.append({"loan_id": loan.loan,
                               "member": loan.member.name,
                               "book": loan.book.title,
                               "due_date": loan.due_date.strftime("%Y-%m-%d"),
                               "fine": fine})
        return report
    def save_to_json(self , filename="library_data.json"):
        data = {"books": [b.to_dict() for b in self.books.values()],
                "members": [m.to_dict() for m in self.members.values()],
                "loans": [l.to_dict() for l in self.loans]}
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            print(f"Veriler '{filename}' dosyasına kaydedildi.")              



