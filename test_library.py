import unittest
from datetime import date

from library import Library, LibraryError, fine


class TestLibrary(unittest.TestCase):
    def setUp(self):
        self.lib = Library(":memory:")
        self.book = self.lib.add_book("Introduction to Algorithms", "CLRS", copies=1)
        self.member = self.lib.add_member("Asha", "23BCE1001")

    def tearDown(self):
        self.lib.close()

    def test_issue_reduces_availability(self):
        self.assertEqual(self.lib.available(self.book), 1)
        self.lib.issue(self.book, self.member, date(2026, 1, 1))
        self.assertEqual(self.lib.available(self.book), 0)

    def test_cannot_issue_when_none_left(self):
        self.lib.issue(self.book, self.member)
        with self.assertRaises(LibraryError):
            self.lib.issue(self.book, self.member)

    def test_return_on_time_no_fine(self):
        loan = self.lib.issue(self.book, self.member, date(2026, 1, 1))
        self.assertEqual(self.lib.return_book(loan, date(2026, 1, 10)), 0)
        self.assertEqual(self.lib.available(self.book), 1)

    def test_late_return_fine(self):
        loan = self.lib.issue(self.book, self.member, date(2026, 1, 1))  # due 15 Jan
        self.assertEqual(self.lib.return_book(loan, date(2026, 1, 20)), 10)

    def test_double_return(self):
        loan = self.lib.issue(self.book, self.member)
        self.lib.return_book(loan)
        with self.assertRaises(LibraryError):
            self.lib.return_book(loan)

    def test_duplicate_member(self):
        with self.assertRaises(LibraryError):
            self.lib.add_member("Asha again", "23BCE1001")

    def test_search(self):
        self.assertEqual(len(self.lib.search("algo")), 1)
        self.assertEqual(len(self.lib.search("clrs")), 1)
        self.assertEqual(len(self.lib.search("python")), 0)

    def test_overdue(self):
        self.lib.issue(self.book, self.member, date(2026, 1, 1))
        self.assertEqual(len(self.lib.overdue(date(2026, 1, 10))), 0)
        self.assertEqual(len(self.lib.overdue(date(2026, 2, 1))), 1)

    def test_fine_function(self):
        self.assertEqual(fine(date(2026, 1, 15), date(2026, 1, 14)), 0)
        self.assertEqual(fine(date(2026, 1, 15), date(2026, 1, 18)), 6)


if __name__ == "__main__":
    unittest.main()
