import library_code
from datetime import datetime
from common import BookNotAvailableError, InvalidInputError
class Book: 
    def __init__(self, book: int, title: str, author, genre: str, pub_year: int):
        if not isinstance(book, int) or book <=0:
            raise InvalidInputError("Book must be a positive integer.")
        if not title or not isinstance(title, str) or not title.strip():
            raise InvalidInputError("Book title cannot be empty.")
        if not genre or not isinstance(genre, str) or not genre.strip():
            raise InvalidInputError("Book genre cannot be empty.")
        current_year = datetime.now().year
        if not isinstance(pub_year, int) or pub_year < 1450 or pub_year > current_year:
            raise InvalidInputError(f"Publication year must be between 1450 and {current_year}.")
        self._book = book
        self._title = title.strip()
        self._author = author
        self._genre = genre.strip()
        self._pub_year = pub_year
        self._is_borrowed = False
        self._borrow_count = 0
    def to_dict(self):
        return {"book": self.book,
                 "title": self.title,
                   "author": self.author.to_dict() if isinstance(self.author, Author) else self.author,
                     "genre": self.genre,
                       "pub_year": self.pub_year,
                       "is_borrowed": self._is_borrowed, "borrow_count": self._borrow_count}
    @property
    def book(self):
        return self._book
    @property
    def title(self):
        return self._title
    @property
    def author(self):
        return  self._author
    @property
    def genre(self):
        return self._genre
    @property
    def pub_year(self):
        return self._pub_year
    @property
    def is_borrowed(self):
        return self._is_borrowed
    @property
    def borrow_count(self):
        return self._borrow_count
    def mark_borrowed(self):
        if self._is_borrowed:
            raise BookNotAvailableError(f"'{self._title}' is currently borrowed by another member.")
        self._is_borrowed = True
        self._borrow_count += 1
    def mark_returned(self):
        self._is_borrowed = False
    @classmethod
    def from_dict(cls, data):
        author_raw = data["author"]
        author = Author.from_dict(author_raw) if isinstance(author_raw, dict) else author_raw
        book = cls(data["book"], data["title"], author, data["genre"], data["pub_year"]) 
        book._is_borrowed = data.get("is_borrowed", False)
        book._borrow_count = data.get("borrow_count", 0)
        return book       
            

class Author:
    def __init__(self, author: int, name: str):
        if not isinstance(author, int) or author <= 0:
            raise InvalidInputError("Author must be positive integer.")
        if not name or not isinstance(name, str) or not name.strip():
            raise InvalidInputError("Author name cannot be emppty.")
        self._author = author
        self._name = name.strip()

    @property
    def author(self):
        return self._author

    @property
    def name(self):
        return self._name            
    def to_dict(self):
        return {"author": self._author, "name": self._name}
    @classmethod
    def from_dict(cls, data):
        return cls(data["author"], data["name"])
    

    
