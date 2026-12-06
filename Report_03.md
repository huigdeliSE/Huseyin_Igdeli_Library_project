Stage 3 extends the core system with time-based business rules, a content-based recommendation engine, administrative overdue reporting, and data persistence via JSON serialization.

Implemented Methods & Functionalities:
Loan.calculate_fine(current_date)

Implements time-based logic using Python's datetime and timedelta modules. It compares return_date (or current_date) against due_date (defaulting to 14 days post-loan) and multiplies overdue days by the class constant DAILY_FINE_RATE.

Library.recommend_books(member_id, limit)

A content-based filtering recommendation algorithm. It analyzes member.borrow_history using collections.Counter to identify the user's most frequently read genres.

Filters out books the member has already read or books currently borrowed, prioritizes available books in the member's favorite genres sorted by popularity, and falls back to overall popular books if fewer than limit recommendations are found.

Library.generate_overdue_report(current_date)

Scans all active loans (return_date is None) where current_date > due_date, dynamically computes accrued fines, and compiles a structured summary report for library management.

Library.save_to_json(filename) & .to_dict() Serialization Methods

Provides file-based data persistence by converting complex object graphs (Book, Member, Loan) into JSON-serializable dictionaries and writing them to library_data.json.

Object-Oriented Programming (OOP) Principles Applied:

Abstraction: Complex operations—such as fine calculation, multi-step genre-based recommendation filtering, and JSON serialization—are abstracted behind clean, single-responsibility methods (calculate_fine(), recommend_books(), save_to_json()), hiding internal data structures from the caller.

Single Responsibility Principle (SRP): Responsibilities are strictly separated across classes: Loan is responsible for due-date tracking and fine math, Member maintains reading history, and Library orchestrates cross-entity analytics (recommendations and management reports).

Serialization Pattern (to_dict): Each domain model (Author, Book, Member, Loan) implements its own to_dict() method, delegating object-to-dictionary conversion to the class that owns the data rather than exposing private structures externally.

Class-Level Constants: Loan.DAILY_FINE_RATE is defined as a class attribute rather than an instance attribute, ensuring consistent fine calculation rules across all Loan instances while allowing centralized configuration.