from decimal import Decimal
from abc import ABC, abstractmethod
from book_system import Book
from common import BorrowLimitExceededError, InvalidInputError
class Member(ABC):
    def __init__(self, member: int, name: str):
        if not isinstance(member, int) or member <= 0:
            raise InvalidInputError("Member must be positivie integer.")
        if not name or not isinstance(name, str) or not name.strip():
            raise InvalidInputError("Member name cannot be empty.")
        self._member = member
        self._name = name.strip()        
        self._borrowed_books = []
        self._borrow_history = []
    @property
    def member(self):
        return self._member

    @property
    def name(self):
        return self._name
    @property
    def borrowed_books(self):
        return list(self._borrowed_books)
    @property
    def borrow_history(self):
        return list(self._borrow_history) 
    @abstractmethod
    def get_borrow_limit(self) -> int:
        """Maximum concurrent books allowed for this member type."""
        pass
    @abstractmethod
    def get_fine_discount_rate(self) -> Decimal:
        """Discount ratio applied to overdue fines (0.00 to 1.00)."""
        pass
    def add_borrowed_book(self, book: Book):
        if len(self._borrowed_books) >= self.get_borrow_limit():
            raise BorrowLimitExceededError(f"{self._name} has reached the maximum borrow limit({self.get_borrow_limit()}).")
        self._borrowed_books.append(book)
        self._borrow_history.append(book)
    def remove_borrowed_book(self, book: Book):
        if book in self.borrowed_books:
            self.borrowed_books.remove(book)      
        
    def to_dict(self):
        return {"member": self.member,
                "name": self.name, 
                "borrowed_books": [b.book for b in self.borrowed_books], 
                "borrow_history": [b.book for b in self.borrow_history]
                }    
class StudentMember(Member):
    """Undergraduate/Graduate student number: max 3 books, 50% fine discount."""

    def get_borrow_limit(self) -> int:
        return 3
    def get_fine_discount_rate(self) -> Decimal:
        return Decimal("0.50")
class AcademicMember(Member):
    """Faculty/Researcher member: max 10 books, standard fine rate."""

    def get_borrow_limit(self) -> int:
        return 10
    def get_fine_discount_rate(self) -> Decimal:
        return Decimal("0.00")
        
    
        
        