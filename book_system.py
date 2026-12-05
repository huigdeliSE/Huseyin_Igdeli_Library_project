import library_code
class Book: 
    def __init__(self, book, title, author, genre, pub_year):
        self.book = book
        self.title = title
        self.author = author
        self.genre = genre
        self.pub_year = pub_year
        self.is_borrowed = False
        self.borrow_count = 0
    def to_dict(self):
        return {"book": self.book,
                 "title": self.title,
                   "author": self.author.name if isinstance(self.author, Author) else self.author,
                     "genre": self.genre,
                       "pub_year": self.pub_year,
                       "is_borrewed": self.is_borrowed, "borrow_count": self.borrow_count}
            

class Author:
    def __init__(self, author, name):
        self.author = author
        self.name = name        
    def to_dict(self):
        return {"author": self.author, "name": self.name}
<<<<<<< HEAD
    
=======
        

>>>>>>> f324e43 (Stage_03 commits)
