import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Set, Tuple

# --- Constants ---
SEAT_AVAILABLE = 'O'
SEAT_BOOKED = 'X'

# --- Core Classes ---
class Movie:
    """
    Represents a movie with a unique ID and details.
    """
    def __init__(self, title: str, duration_minutes: int, genre: str):
        self.movie_id = str(uuid.uuid4())
        self.title = title
        self.duration_minutes = duration_minutes
        self.genre = genre

    def __repr__(self) -> str:
        return f"Movie(title='{self.title}', duration={self.duration_minutes} min)"

class Theater:
    """
    Represents a single cinema hall with a defined seating layout.
    """
    def __init__(self, theater_id: int, num_rows: int, seats_per_row: int):
        self.theater_id = theater_id
        self.num_rows = num_rows
        self.seats_per_row = seats_per_row
        self.seat_layout = self._create_seat_layout()

    def _create_seat_layout(self) -> Dict[str, Dict[int, str]]:
        """
        Creates a dictionary to represent the theater's seat layout.
        Example: {'A': {1: 'O', 2: 'O'}, 'B': {1: 'O', 2: 'O'}}
        """
        layout = {}
        for row_idx in range(self.num_rows):
            row_letter = chr(ord('A') + row_idx)
            layout[row_letter] = {col: SEAT_AVAILABLE for col in range(1, self.seats_per_row + 1)}
        return layout

    def display_seats(self, booked_seats: Set[Tuple[str, int]]):
        """Prints the current seating chart, marking booked seats."""
        print(f"--- Seating for Theater {self.theater_id} ---")
        header = "   " + " ".join(f"{col:2}" for col in range(1, self.seats_per_row + 1))
        print(header)
        for row, seats in self.seat_layout.items():
            row_str = f"{row} |"
            for col in range(1, self.seats_per_row + 1):
                if (row, col) in booked_seats:
                    row_str += f" {SEAT_BOOKED:2}"
                else:
                    row_str += f" {SEAT_AVAILABLE:2}"
            print(row_str)
        print(" 'O' = Available, 'X' = Booked")

class Showtime:
    """
    Represents a specific screening of a movie in a theater at a given time.
    """
    def __init__(self, showtime_id: str, movie: Movie, theater: Theater, start_time: datetime):
        self.showtime_id = showtime_id
        self.movie = movie
        self.theater = theater
        self.start_time = start_time
        self.booked_seats: Set[Tuple[str, int]] = set()

    def is_seat_available(self, seats: List[Tuple[str, int]]) -> bool:
        """
        Checks if all specified seats are available.
        """
        for row, col in seats:
            if row not in self.theater.seat_layout or col not in self.theater.seat_layout[row] or (row, col) in self.booked_seats:
                return False
        return True

    def book_seats(self, seats: List[Tuple[str, int]]) -> bool:
        """
        Marks seats as booked if they are available.
        """
        if self.is_seat_available(seats):
            for seat in seats:
                self.booked_seats.add(seat)
            return True
        return False

    def cancel_booking(self, seats: List[Tuple[str, int]]):
        """
        Frees up seats from a canceled booking.
        """
        for seat in seats:
            if seat in self.booked_seats:
                self.booked_seats.remove(seat)

    def __repr__(self) -> str:
        return (f"Showtime(movie='{self.movie.title}', theater={self.theater.theater_id}, "
                f"time={self.start_time.strftime('%Y-%m-%d %H:%M')})")

class Booking:
    """
    Represents a user's ticket booking.
    """
    def __init__(self, booking_id: str, showtime: Showtime, user_name: str, seats: List[Tuple[str, int]]):
        self.booking_id = booking_id
        self.showtime = showtime
        self.user_name = user_name
        self.seats = seats

    def __repr__(self) -> str:
        seats_str = ", ".join([f"{row}{col}" for row, col in self.seats])
        return (f"Booking(id='{self.booking_id}', user='{self.user_name}', "
                f"movie='{self.showtime.movie.title}', seats=[{seats_str}])")

class MovieBookingSystem:
    """
    The main class for managing all aspects of the booking system.
    """
    def __init__(self):
        self.movies: Dict[str, Movie] = {}
        self.theaters: Dict[int, Theater] = {}
        self.showtimes: Dict[str, Showtime] = {}
        self.bookings: Dict[str, Booking] = {}

    def add_movie(self, title: str, duration_minutes: int, genre: str) -> Movie:
        """Adds a new movie to the system."""
        movie = Movie(title, duration_minutes, genre)
        self.movies[movie.movie_id] = movie
        print(f"Added movie: {movie}")
        return movie

    def add_theater(self, num_rows: int, seats_per_row: int) -> Theater:
        """Adds a new theater to the system."""
        theater_id = len(self.theaters) + 1
        theater = Theater(theater_id, num_rows, seats_per_row)
        self.theaters[theater_id] = theater
        print(f"Added theater: Theater {theater_id} with {num_rows}x{seats_per_row} seats.")
        return theater

    def schedule_showtime(self, movie_id: str, theater_id: int, start_time: datetime) -> Showtime | None:
        """Schedules a new showtime for a movie in a theater."""
        movie = self.movies.get(movie_id)
        theater = self.theaters.get(theater_id)

        if not movie:
            print(f"Error: Movie with ID {movie_id} not found.")
            return None
        if not theater:
            print(f"Error: Theater with ID {theater_id} not found.")
            return None

        showtime_id = str(uuid.uuid4())
        showtime = Showtime(showtime_id, movie, theater, start_time)
        self.showtimes[showtime_id] = showtime
        print(f"Scheduled showtime: {showtime}")
        return showtime

    def display_showtime_seats(self, showtime_id: str):
        """Displays the seating chart for a specific showtime."""
        showtime = self.showtimes.get(showtime_id)
        if not showtime:
            print(f"Error: Showtime with ID {showtime_id} not found.")
            return

        print(f"\n--- Seating for {showtime.movie.title} at {showtime.start_time.strftime('%H:%M')} ---")
        showtime.theater.display_seats(showtime.booked_seats)

    def book_tickets(self, showtime_id: str, user_name: str, seats: List[Tuple[str, int]]) -> Booking | None:
        """
        Books tickets for a given showtime and user.
        """
        showtime = self.showtimes.get(showtime_id)
        if not showtime:
            print(f"Error: Showtime with ID {showtime_id} not found.")
            return None

        if showtime.book_seats(seats):
            booking_id = str(uuid.uuid4())
            booking = Booking(booking_id, showtime, user_name, seats)
            self.bookings[booking_id] = booking
            print(f"Success: {user_name} booked seats {seats} for '{showtime.movie.title}'.")
            return booking
        else:
            print(f"Failure: One or more of the requested seats {seats} are not available.")
            return None

    def cancel_booking(self, booking_id: str):
        """
        Cancels a booking, freeing up the seats.
        """
        booking = self.bookings.get(booking_id)
        if not booking:
            print(f"Error: Booking with ID {booking_id} not found.")
            return

        showtime = booking.showtime
        showtime.cancel_booking(booking.seats)
        del self.bookings[booking_id]
        print(f"Booking {booking_id} has been canceled. Seats {booking.seats} are now available.")

# --- Main Demonstration of the System ---
if __name__ == "__main__":
    # Initialize the booking system
    booking_system = MovieBookingSystem()

    # --- Setup: Add movies and theaters ---
    movie1 = booking_system.add_movie("The Matrix", 136, "Sci-Fi")
    movie2 = booking_system.add_movie("Inception", 148, "Sci-Fi/Thriller")

    theater1 = booking_system.add_theater(num_rows=5, seats_per_row=10)
    theater2 = booking_system.add_theater(num_rows=8, seats_per_row=12)

    # --- Scheduling showtimes ---
    showtime1_id = booking_system.schedule_showtime(movie1.movie_id, theater1.theater_id, datetime(2025, 8, 10, 19, 0)).showtime_id
    showtime2_id = booking_system.schedule_showtime(movie2.movie_id, theater2.theater_id, datetime(2025, 8, 10, 20, 30)).showtime_id

    # --- Display initial seating chart ---
    booking_system.display_showtime_seats(showtime1_id)

    # --- Simulate ticket booking ---
    print("\n--- Simulating Bookings ---")
    booking1 = booking_system.book_tickets(showtime1_id, "Alice", [('A', 1), ('A', 2), ('A', 3)])
    booking2 = booking_system.book_tickets(showtime1_id, "Bob", [('B', 5), ('C', 10)])
    
    # Attempt to book an already taken seat
    booking_system.book_tickets(showtime1_id, "Charlie", [('A', 2)])

    # --- Display updated seating chart ---
    booking_system.display_showtime_seats(showtime1_id)

    # --- Simulate booking cancellation ---
    if booking1:
        print("\n--- Simulating Booking Cancellation ---")
        booking_system.cancel_booking(booking1.booking_id)

    # --- Final seating chart after cancellation ---
    booking_system.display_showtime_seats(showtime1_id)
