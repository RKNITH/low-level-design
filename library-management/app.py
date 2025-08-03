import uuid
from enum import Enum
from typing import List, Dict

# --- Enums and Constants ---
class BookStatus(Enum):
    """
    Defines the status of a book in the library.
    """
    AVAILABLE = 1
    BORROWED = 2

# --- Core Classes ---
class Book:
    """
    Represents a single book with its details and current status.
    """
    def __init__(self, title: str, author: str, isbn: str):
        self.title = title
        self.author = author
        self.isbn = isbn  # ISBN is a unique identifier for the book
        self.status = BookStatus.AVAILABLE
        self.borrowed_by = None  # Stores the member_id of the borrower

    def __repr__(self) -> str:
        return f"Book(title='{self.title}', author='{self.author}', isbn='{self.isbn}', status={self.status.name})"

    def is_available(self) -> bool:
        """Checks if the book is currently available for borrowing."""
        return self.status == BookStatus.AVAILABLE

    def borrow(self, member_id: str) -> bool:
        """
        Marks the book as borrowed by a specific member.
        Returns True on success, False if the book is not available.
        """
        if self.is_available():
            self.status = BookStatus.BORROWED
            self.borrowed_by = member_id
            return True
        return False

    def return_book(self) -> bool:
        """
        Marks the book as available again.
        Returns True on success, False if the book was not borrowed.
        """
        if self.status == BookStatus.BORROWED:
            self.status = BookStatus.AVAILABLE
            self.borrowed_by = None
            return True
        return False

class Member:
    """
    Represents a library member.
    """
    def __init__(self, name: str, member_id: str):
        self.name = name
        self.member_id = member_id
        self.borrowed_books: List[Book] = []

    def __repr__(self) -> str:
        return f"Member(name='{self.name}', member_id='{self.member_id}')"

    def borrow_book(self, book: Book) -> bool:
        """
        Adds a book to the member's list of borrowed books.
        """
        if book.borrow(self.member_id):
            self.borrowed_books.append(book)
            return True
        return False

    def return_book(self, book: Book) -> bool:
        """
        Removes a book from the member's list and returns it to the library.
        """
        if book in self.borrowed_books and book.return_book():
            self.borrowed_books.remove(book)
            return True
        return False

class Library:
    """
    The main class that manages the collection of books and members.
    It provides all the functionalities for a library management system.
    """
    def __init__(self):
        self.books: Dict[str, Book] = {}       # Key: ISBN, Value: Book object
        self.members: Dict[str, Member] = {}   # Key: member_id, Value: Member object

    def add_book(self, title: str, author: str, isbn: str):
        """Adds a new book to the library's collection."""
        if isbn in self.books:
            print(f"Error: A book with ISBN {isbn} already exists.")
            return
        new_book = Book(title, author, isbn)
        self.books[isbn] = new_book
        print(f"Book '{title}' by {author} added to the library.")

    def add_member(self, name: str) -> Member:
        """Creates a new member and adds them to the library."""
        member_id = str(uuid.uuid4())
        new_member = Member(name, member_id)
        self.members[member_id] = new_member
        print(f"New member '{name}' added with ID: {member_id}.")
        return new_member

    def get_book_by_isbn(self, isbn: str) -> Book | None:
        """Finds and returns a book by its ISBN."""
        return self.books.get(isbn)

    def get_member_by_id(self, member_id: str) -> Member | None:
        """Finds and returns a member by their ID."""
        return self.members.get(member_id)
    
    def search_books(self, query: str) -> List[Book]:
        """
        Searches for books by title or author.
        The search is case-insensitive.
        """
        found_books = []
        for book in self.books.values():
            if query.lower() in book.title.lower() or query.lower() in book.author.lower():
                found_books.append(book)
        return found_books

    def borrow_book(self, member_id: str, isbn: str) -> bool:
        """
        Allows a member to borrow a specific book.
        Checks for member and book existence and availability.
        """
        member = self.get_member_by_id(member_id)
        book = self.get_book_by_isbn(isbn)

        if not member:
            print(f"Error: Member with ID {member_id} not found.")
            return False
        if not book:
            print(f"Error: Book with ISBN {isbn} not found.")
            return False
        
        if member.borrow_book(book):
            print(f"Success: Member '{member.name}' has borrowed '{book.title}'.")
            return True
        else:
            print(f"Failure: Book '{book.title}' is currently unavailable.")
            return False

    def return_book(self, member_id: str, isbn: str) -> bool:
        """
        Allows a member to return a book.
        """
        member = self.get_member_by_id(member_id)
        book = self.get_book_by_isbn(isbn)

        if not member:
            print(f"Error: Member with ID {member_id} not found.")
            return False
        if not book:
            print(f"Error: Book with ISBN {isbn} not found.")
            return False
            
        if book not in member.borrowed_books:
            print(f"Error: Member '{member.name}' did not borrow the book '{book.title}'.")
            return False
            
        if member.return_book(book):
            print(f"Success: Member '{member.name}' has returned '{book.title}'.")
            return True
        else:
            print(f"Failure: Could not return book '{book.title}'.")
            return False

    def display_all_books(self):
        """Prints a list of all books and their statuses."""
        print("\n--- All Books in the Library ---")
        if not self.books:
            print("The library has no books yet.")
            return
        for book in self.books.values():
            status = "Available" if book.is_available() else f"Borrowed by Member ID: {book.borrowed_by}"
            print(f"Title: {book.title}, Author: {book.author}, ISBN: {book.isbn}, Status: {status}")

    def display_member_borrowed_books(self, member_id: str):
        """Prints a list of all books borrowed by a specific member."""
        member = self.get_member_by_id(member_id)
        if not member:
            print(f"Error: Member with ID {member_id} not found.")
            return
        
        print(f"\n--- Books borrowed by {member.name} ---")
        if not member.borrowed_books:
            print("No books currently borrowed.")
            return
        
        for book in member.borrowed_books:
            print(f"  - {book.title} by {book.author}")

# --- Main Demonstration of the System ---
if __name__ == "__main__":
    # Initialize the library
    my_library = Library()

    # Add some books to the library
    my_library.add_book("The Hitchhiker's Guide to the Galaxy", "Douglas Adams", "978-0345391803")
    my_library.add_book("1984", "George Orwell", "978-0451524935")
    my_library.add_book("To Kill a Mockingbird", "Harper Lee", "978-0061120084")
    my_library.add_book("The Hitchhiker's Guide to the Galaxy", "Douglas Adams", "978-0345391803") # Attempt to add a duplicate ISBN

    # Add some members to the library
    member1 = my_library.add_member("Alice")
    member2 = my_library.add_member("Bob")

    # Display all books in the library
    my_library.display_all_books()

    # --- Simulate borrowing books ---
    print("\n--- Simulating borrowing ---")
    my_library.borrow_book(member1.member_id, "978-0451524935")  # Alice borrows "1984"
    my_library.borrow_book(member2.member_id, "978-0061120084")  # Bob borrows "To Kill a Mockingbird"
    my_library.borrow_book(member1.member_id, "978-0451524935")  # Alice tries to borrow "1984" again (should fail)

    # Display Alice's borrowed books
    my_library.display_member_borrowed_books(member1.member_id)

    # Display all books again to see status changes
    my_library.display_all_books()

    # --- Simulate returning a book ---
    print("\n--- Simulating returning a book ---")
    my_library.return_book(member1.member_id, "978-0451524935")  # Alice returns "1984"
    my_library.return_book(member2.member_id, "978-0451524935")  # Bob tries to return a book he didn't borrow (should fail)

    # Display all books one last time
    my_library.display_all_books()

    # --- Simulating searching for books ---
    print("\n--- Simulating searching ---")
    search_results = my_library.search_books("hitchhiker")
    print(f"Books found for 'hitchhiker': {search_results}")
    
    search_results = my_library.search_books("george")
    print(f"Books found for 'george': {search_results}")
