Stage 2 builds upon the object-oriented foundation established in Stage 1 by implementing the operational workflows of the library (borrow, return, search) along with tracking and sorting algorithms.

Implemented Methods & Functionalities:
Library.borrow_book(member_id, book_id, loan_date)

Validates the existence of both the member and the book, and verifies availability (is_borrowed).

Updates object states (book.is_borrowed = True, increments book.borrow_count), appends the book to member.borrowed_books and member.borrow_history, and instantiates a new Loan object recorded in self.loans.

Library.return_book(member_id, book_id, return_date)

Locates the active Loan instance matching the member and book where return_date is None.

Marks the loan as returned, resets book.is_borrowed = False, removes the book from the member's active list, and triggers Loan.calculate_fine() to check for late fees.

Library.search_books(query)

Implements a case-insensitive substring matching algorithm across multiple attributes (book.title, book.author.name, and book.genre), returning a filtered list of matching Book objects.

Library.sort_books(by, reverse)

Uses Python's Timsort (sorted()) with custom lambda key functions to rank books either by popularity (borrow_count) or publication date (publication_year), fulfilling the requirement to compute frequently borrowed items and order catalog results.

Object-Oriented Programming (OOP) Principles Applied:
Encapsulation & State Management: Each class manages its own state transitions cleanly. For instance, Book encapsulates its availability (is_borrowed) and popularity metric (borrow_count), while Member encapsulates both active loans (borrowed_books) and historical records (borrow_history).

Association & Aggregation: The Library class acts as a central coordinator (aggregator) managing collections of Book, Member, and Loan objects, while Loan establishes an association class linking a specific Member instance to a Book instance.

Polymorphic / Duck-Typed Attribute Handling: In search_books() and Book.to_dict(), isinstance(book.author, Author) is used to seamlessly handle author whether it is passed as an Author object or a plain string.