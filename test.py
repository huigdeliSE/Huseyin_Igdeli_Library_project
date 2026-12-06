from library_management import Library
from library_management import Author
from book_system import Book
from member_system import Member
if __name__ == "__main__":
    library = Library()

    a1 = Author(1, "George Orwell")
    a2 = Author(2, "J.R.R. Tolkien")
    a3 = Author(3, "Frank Herbert")
    

    b1 = Book(101, "1984", a1, "Dystopia", 1949)
    b2 = Book(102, "Animal Farm", a1, "Dystopia", 1945)
    b3 = Book(103, "The Hobbit", a2, "Fantasy", 1937)
    b4 = Book(104, "Dune", a3, "Sci-Fi", 1965)
   
    for b in [b1, b2, b3, b4]:
        library.add_book(b)

    m1 = Member(1, "Hüseyin İğdeli")
    library.register_member(m1)

    library.borrow_book(1, 102)
    library.return_book(1, 102)

    recommendations = library.recommend_books(1)
    print("\nHüseyin için Önerilen Kitaplar:")
    for r in recommendations:
        print(f"-{r.title} ({r.genre})")

    search_results = library.search_books("Dystopia")
    print(f"\n'Dystopia' arama sonucu: {[b.title for b in search_results]}")

    library.save_to_json()    


from library_management import Library
from library_management import Author
from book_system import Book
from member_system import Member
if __name__ == "__main__":
    library = Library()

    a1 = Author(1, "George Orwell")
    a2 = Author(2, "J.R.R. Tolkien")
    a3 = Author(3, "Frank Herbert")
    

    b1 = Book(101, "1984", a1, "Dystopia", 1949)
    b2 = Book(102, "Animal Farm", a1, "Dystopia", 1945)
    b3 = Book(103, "The Hobbit", a2, "Fantasy", 1937)
    b4 = Book(104, "Dune", a3, "Sci-Fi", 1965)
   
    for b in [b1, b2, b3, b4]:
        library.add_book(b)

    m1 = Member(1, "Hüseyin İğdeli")
    library.register_member(m1)

    library.borrow_book(1, 102)
    library.return_book(1, 102)

    recommendations = library.recommend_books(1)
    print("\nHüseyin için Önerilen Kitaplar:")
    for r in recommendations:
        print(f"-{r.title} ({r.genre})")

    search_results = library.search_books("Dystopia")
    print(f"\n'Dystopia' arama sonucu: {[b.title for b in search_results]}")

    library.save_to_json()    
