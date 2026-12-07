import os
import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta
from decimal import Decimal
from library_management import (AcademicMember,
    Author,
    Book,
    BookNotAvailableError,
    BorrowLimitExceededError,
    InvalidInputError,
    Library,
    Money,
    StudentMember)

class TestLibrarySystem(unittest.TestCase):
    def setUp(self):
        self.lib = Library(reference_path="non_existent_config.json")
        self.author = Author(1, "George Orwell")
        self.b1 = Book(101, "1984", self.author, "Dystopia", 1949)
        self.b2 = Book(102, "Animal Farm", self.author, "Dystopia", 1945)
        self.b3 = Book(103, "Homage to Catalonia", self.author, "History", 1938)
        self.b4 = Book(104, "Keep the Aspidistra Flying", self.author, "Fiction", 1936)

        for b in [self.b1, self.b2, self.b3, self.b4]:
            self.lib.add_book(b)
        self.student = StudentMember(1, "Hüseyin")
        self.academic = AcademicMember(2, "Prof. Hüso")
        self.lib.register_member(self.student)
        self.lib.register_member(self.academic)

    def test_01_money_value_object_math_and_currency_mismatch(self):
        m1 = Money(Decimal("10.50"), "TRY")
        m2 = Money(Decimal("4.50"), "TRY")
        self.assertEqual(m1 + m2, Money(Decimal("15.00"), "TRY"))
        self.assertEqual(m1 - m2, Money(Decimal("6.00"), "TRY"))
        with self.assertRaises(ValueError):
            _ = m1 + Money(Decimal("5.00"), "USD")

    def test_02_money_immutability(self):
        m = Money(Decimal("20.00"), "TRY")
        with self.assertRaises(FrozenInstanceError):
            m.amount = Decimal("50.00")

    def test_03_invalid_inputs_rejected(self):
        with self.assertRaises(InvalidInputError):
            Book(999, "", self.author, "Drama", 2020)
        with self.assertRaises(InvalidInputError):
            Money(Decimal("-5.00"), "TRY")

    def test_04_borrow_and_unavailable_book_error(self):
        self.lib.borrow_book(1, 101)
        self.assertTrue(self.lib.books[101].is_borrowed)
        with self.assertRaises(BookNotAvailableError):
            self.lib.borrow_book(2, 101)

    def test_05_student_borrow_limit_exceeded(self):
        self.lib.borrow_book(1, 101)
        self.lib.borrow_book(1, 102)
        self.lib.borrow_book(1, 103)
        with self.assertRaises(BorrowLimitExceededError):
            self.lib.borrow_book(1, 104)

    def test_06_polymorphic_fine_calculation(self):
        # 20 days ago -> 6 days overdue * 4.00 TRY = 24.00 TRY gross
        past = datetime.now() - timedelta(days=20)
        self.lib.borrow_book(1, 101, loan_date=past)  # Student: 50% discount -> 12.00 TRY
        self.lib.borrow_book(2, 102, loan_date=past)  # Academic: 0% discount -> 24.00 TRY

        student_fine = self.lib.return_book(1, 101)
        academic_fine = self.lib.return_book(2, 102)

        self.assertEqual(student_fine, Money(Decimal("12.00"), "TRY"))
        self.assertEqual(academic_fine, Money(Decimal("24.00"), "TRY"))

    def test_07_multidimensional_search_and_empty_result(self):
        res = self.lib.search_books(genre="Dystopia", min_year=1946, max_year=1950, only_available=True)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].title, "1984")

        empty = self.lib.search_books(query="NonExistentTitle")
        self.assertEqual(empty, [])

    def test_08_iterative_total_and_logs(self):
        past = datetime.now() - timedelta(days=19)  # 5 days overdue -> Academic fine 20.00 TRY
        self.lib.borrow_book(2, 101, loan_date=past)
        self.lib.return_book(2, 101)
        self.assertEqual(self.lib.compute_total_fines_collected(), Money(Decimal("20.00"), "TRY"))

    def test_09_anomaly_detection(self):
        today = datetime.now()
        for bid in [101, 102, 103, 104]:
            self.lib.borrow_book(2, bid, loan_date=today)
        anomalies = self.lib.detect_anomalies()
        self.assertTrue(any("Burst Activity Alert" in a for a in anomalies))

    def test_10_persistence_roundtrip_and_corrupt_file(self):
        test_file = "test_temp_library.json"
        self.lib.borrow_book(1, 101)
        self.lib.save_to_json(test_file)

        new_lib = Library()
        self.assertTrue(new_lib.load_from_json(test_file))
        self.assertTrue(new_lib.books[101].is_borrowed)
        self.assertEqual(len(new_lib.members[1].borrowed_books), 1)

        with open(test_file, "w", encoding="utf-8") as f:
            f.write("{corrupt json!!!")
        self.assertFalse(new_lib.load_from_json(test_file))

        if os.path.exists(test_file):
            os.remove(test_file)


if __name__ == "__main__":
    unittest.main()       