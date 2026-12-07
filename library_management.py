import json
import os
from collections import Counter
from datetime import datetime
from decimal import Decimal

from book_system import Author, Book
from common import (
    BookNotAvailableError,
    BorrowLimitExceededError,
    InvalidInputError,
    Money,
    OperationLog,
)
from loan_system import Loan
from member_system import AcademicMember, Member, StudentMember


class Library:
    def __init__(self, reference_path="reference_rates.json"):
        self._books = {}
        self._members = {}
        self._loans = []
        self._logs = []
        self._loan_counter = 1
        self.config = self._load_reference_data(reference_path)

    def _load_reference_data(self, path: str) -> dict:
        fallback = {
            "source": "built-in-default-2026",
            "daily_fine_rate": "4.00",
            "currency": "TRY",
            "default_due_days": 14,
            "burst_borrow_threshold": 3,
            "high_fine_threshold": "40.00",
        }
        if not os.path.exists(path):
            return fallback
        try:
            with open(path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if not isinstance(loaded, dict):
                    return fallback
                return {**fallback, **loaded}
        except (json.JSONDecodeError, OSError, ValueError):
            return fallback

    @property
    def books(self):
        return dict(self._books)

    @property
    def members(self):
        return dict(self._members)

    @property
    def loans(self):
        return list(self._loans)

    @property
    def logs(self):
        return list(self._logs)

    def _append_log(self, operation_type: str, entity_id: int, value: Money, resulting_state: str, when=None):
        ts = (when or datetime.now()).isoformat()
        self._logs.append(OperationLog(ts, operation_type, entity_id, value, resulting_state))

    def add_book(self, book: Book):
        if not isinstance(book, Book):
            raise InvalidInputError("Expected a Book instance.")
        if book.book in self._books:
            raise InvalidInputError(f"Book ID {book.book} already exists.")

        self._books[book.book] = book
        currency = self.config["currency"]
        self._append_log("ADD_BOOK", book.book, Money(Decimal("0.00"), currency), "AVAILABLE")

    def register_member(self, member: Member):
        if not isinstance(member, Member):
            raise InvalidInputError("Expected a Member subclass instance.")
        if member.member in self._members:
            raise InvalidInputError(f"Member ID {member.member} already exists.")

        self._members[member.member] = member
        currency = self.config["currency"]
        self._append_log("REGISTER_MEMBER", member.member, Money(Decimal("0.00"), currency), "ACTIVE")

    def borrow_book(self, member_id: int, book_id: int, loan_date=None) -> Loan:
        if member_id not in self._members:
            raise InvalidInputError(f"Member ID {member_id} not found.")
        if book_id not in self._books:
            raise InvalidInputError(f"Book ID {book_id} not found.")

        book = self._books[book_id]
        member = self._members[member_id]

        if book.is_borrowed:
            raise BookNotAvailableError(f"'{book.title}' is already borrowed.")
        if len(member.borrowed_books) >= member.get_borrow_limit():
            raise BorrowLimitExceededError(f"{member.name} exceeded borrow limit ({member.get_borrow_limit()}).")

        book.mark_borrowed()
        member.add_borrowed_book(book)
        currency = self.config["currency"]
        daily_rate = Money(Decimal(str(self.config["daily_fine_rate"])), currency)
        due_days = int(self.config["default_due_days"])

        loan = Loan(self._loan_counter, book, member, daily_rate, loan_date=loan_date, due_days=due_days)
        self._loan_counter += 1
        self._loans.append(loan)
        self._append_log("BORROW", book_id, Money(Decimal("0.00"), currency), f"BORROWED_BY_{member_id}", loan.loan_date)
        return loan

    def return_book(self, member_id: int, book_id: int, return_date=None) -> Money:
        member = self._members.get(member_id)
        book = self._books.get(book_id)
        if not member or not book:
            raise InvalidInputError("Invalid member or book.")

        active_loan = next(
            (l for l in self._loans if l.book == book and l.member == member and l.return_date is None),
            None,
        )
        if not active_loan:
            raise InvalidInputError("No active loan found for this member and book.")

        active_loan.return_date = return_date or datetime.now()
        book.mark_returned()
        member.remove_borrowed_book(book)

        fine = active_loan.calculate_fine()
        self._append_log("RETURN", book_id, fine, "RETURNED", active_loan.return_date)
        return fine

    def search_books(self, query="", genre=None, min_year=None, max_year=None, only_available=False):
        if min_year is not None and max_year is not None and min_year > max_year:
            raise InvalidInputError("min_year cannot be greater than max_year.")
        q = query.lower().strip() if query else ""
        g = genre.lower().strip() if genre else ""
        results = []

        for book in self._books.values():
            author_name = book.author.name if isinstance(book.author, Author) else str(book.author)
            if q and (q not in book.title.lower() and q not in author_name.lower() and q not in book.genre.lower()):
                continue
            if g and book.genre.lower() != g:
                continue
            if min_year is not None and book.pub_year < min_year:
                continue
            if max_year is not None and book.pub_year > max_year:
                continue
            if only_available and book.is_borrowed:
                continue
            results.append(book)
        return results

    def sort_books(self, by="popularity", reverse=True):
        if by == "popularity":
            return sorted(self._books.values(), key=lambda b: b.borrow_count, reverse=reverse)
        elif by == "pub_year":
            return sorted(self._books.values(), key=lambda b: b.pub_year, reverse=reverse)
        return list(self._books.values())

    def recommend_books(self, member_id: int, limit=3):
        member = self._members.get(member_id)
        if not member or not member.borrow_history:
            return [b for b in self.sort_books(by="popularity") if not b.is_borrowed][:limit]

        genre_counts = Counter(b.genre for b in member.borrow_history)
        fav_genres = [g for g, _ in genre_counts.most_common()]
        recommendations = []
        read_ids = {b.book for b in member.borrow_history}

        for genre in fav_genres:
            matches = [
                b for b in self._books.values()
                if b.genre == genre and b.book not in read_ids and not b.is_borrowed
            ]
            matches.sort(key=lambda b: b.borrow_count, reverse=True)
            recommendations.extend(matches)

        if len(recommendations) < limit:
            fallback = [
                b for b in self.sort_books(by="popularity")
                if b.book not in read_ids and b not in recommendations and not b.is_borrowed
            ]
            recommendations.extend(fallback)
        return recommendations[:limit]

    def compute_total_fines_collected(self) -> Money:
        total = Money(Decimal("0.00"), self.config["currency"])
        for log in self._logs:
            if log.operation_type == "RETURN":
                total = total + log.value
        return total

    def get_monthly_summary(self) -> dict:
        summary = {}
        currency = self.config["currency"]
        for log in self._logs:
            month_key = log.timestamp[:7]
            if month_key not in summary:
                summary[month_key] = {
                    "borrows": 0,
                    "returns": 0,
                    "total_fines": Money(Decimal("0.00"), currency),
                }
            if log.operation_type == "BORROW":
                summary[month_key]["borrows"] += 1
            elif log.operation_type == "RETURN":
                summary[month_key]["returns"] += 1
                summary[month_key]["total_fines"] = summary[month_key]["total_fines"] + log.value
        return summary

    def generate_overdue_report(self, current_date=None):
        now = current_date or datetime.now()
        report = []
        for loan in self._loans:
            if loan.return_date is None and now > loan.due_date:
                fine = loan.calculate_fine(current_date=now)
                report.append({
                    "loan_id": loan.loan,
                    "member": loan.member.name,
                    "member_type": loan.member.__class__.__name__,
                    "book": loan.book.title,
                    "due_date": loan.due_date.strftime("%Y-%m-%d"),
                    "fine": str(fine),
                })
        return report

    def detect_anomalies(self) -> list:
        anomalies = []
        fine_limit = Decimal(str(self.config["high_fine_threshold"]))
        burst_limit = int(self.config["burst_borrow_threshold"])

        for log in self._logs:
            if log.operation_type == "RETURN" and log.value.amount >= fine_limit:
                anomalies.append(f"High Fine Alert: Book #{log.entity_id} returned with fine {log.value}")

        daily_borrows = Counter((l.member.member, l.loan_date.strftime("%Y-%m-%d")) for l in self._loans)
        for (m_id, day), count in daily_borrows.items():
            if count > burst_limit:
                anomalies.append(f"Burst Activity Alert: Member #{m_id} borrowed {count} books on {day}")
        return anomalies

    def get_analytics(self) -> dict:
        top_books = [
            {"title": b.title, "borrow_count": b.borrow_count}
            for b in self.sort_books(by="popularity")[:3]
        ]
        genre_counts = Counter(l.book.genre for l in self._loans)
        top_genres = genre_counts.most_common(3)
        month_counts = Counter(l.loan_date.strftime("%Y-%m") for l in self._loans)
        busiest_month = month_counts.most_common(1)[0] if month_counts else ("N/A", 0)

        return {
            "top_3_books": top_books,
            "top_3_genres": top_genres,
            "busiest_month": busiest_month,
            "total_fines_collected": str(self.compute_total_fines_collected()),
        }

    def save_to_json(self, filename="library_data.json"):
        data = {
            "loan_counter": self._loan_counter,
            "books": [b.to_dict() for b in self._books.values()],
            "members": [m.to_dict() for m in self._members.values()],
            "loans": [l.to_dict() for l in self._loans],
            "logs": [lg.to_dict() for lg in self._logs],
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def load_from_json(self, filename="library_data.json") -> bool:
        if not os.path.exists(filename):
            return False
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            loaded_books = {b["book"]: Book.from_dict(b) for b in data.get("books", [])}
            loaded_members = {}
            for m in data.get("members", []):
                cls = AcademicMember if m.get("member_type") == "AcademicMember" else StudentMember
                mem = cls(m["member"], m["name"])
                for bid in m.get("borrowed_books", []):
                    if bid in loaded_books:
                        mem._borrowed_books.append(loaded_books[bid])
                for bid in m.get("borrow_history", []):
                    if bid in loaded_books:
                        mem._borrow_history.append(loaded_books[bid])
                loaded_members[mem.member] = mem
            loaded_loans = []
            for l in data.get("loans", []):
                book = loaded_books[l["book"]]
                member = loaded_members[l["member"]]
                rate = Money(Decimal(l["daily_rate"]), l.get("currency", "TRY"))
                loan = Loan(l["loan"], book, member, rate, loan_date=datetime.fromisoformat(l["loan_date"]))
                loan.due_date = datetime.fromisoformat(l["due_date"])
                if l.get("return_date"):
                    loan.return_date = datetime.fromisoformat(l["return_date"])
                loaded_loans.append(loan)
            loaded_logs = [OperationLog.from_dict(lg) for lg in data.get("logs", [])]

            self._books = loaded_books
            self._members = loaded_members
            self._loans = loaded_loans
            self._logs = loaded_logs
            self._loan_counter = data.get("loan_counter", len(loaded_loans) + 1)
            return True
        except (json.JSONDecodeError, KeyError, ValueError, TypeError, InvalidInputError) as e:
            print("JSON YÜKLEME HATASI:", type(e), e)
            return False