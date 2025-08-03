
import datetime
import uuid
from enum import Enum
import math

# --- Enums for Vehicle and Spot Types ---
class VehicleType(Enum):
    """
    Defines the types of vehicles that can use the parking lot.
    Each vehicle type corresponds to a specific parking spot type.
    """
    CAR = 1
    MOTORCYCLE = 2
    TRUCK = 3

# --- Core Classes ---
class Vehicle:
    """
    Represents a generic vehicle. Subclasses will inherit from this base class.
    Each vehicle has a unique license plate.
    """
    def __init__(self, license_plate: str):
        self.license_plate = license_plate
        self.parked_at = None  # Stores a reference to the ParkingSpot object once parked

    def get_license_plate(self) -> str:
        """Returns the vehicle's license plate."""
        return self.license_plate

    def get_vehicle_type(self) -> VehicleType:
        """Abstract method to be implemented by subclasses."""
        raise NotImplementedError

class Car(Vehicle):
    """Represents a car."""
    def __init__(self, license_plate: str):
        super().__init__(license_plate)

    def get_vehicle_type(self) -> VehicleType:
        return VehicleType.CAR

class Motorcycle(Vehicle):
    """Represents a motorcycle."""
    def __init__(self, license_plate: str):
        super().__init__(license_plate)

    def get_vehicle_type(self) -> VehicleType:
        return VehicleType.MOTORCYCLE

class Truck(Vehicle):
    """Represents a truck."""
    def __init__(self, license_plate: str):
        super().__init__(license_plate)

    def get_vehicle_type(self) -> VehicleType:
        return VehicleType.TRUCK

class ParkingSpot:
    """
    Represents a single parking spot on a floor.
    Each spot has a unique ID, a type, and a status (occupied/free).
    """
    def __init__(self, spot_id: str, spot_type: VehicleType):
        self.spot_id = spot_id
        self.spot_type = spot_type
        self.is_occupied = False
        self.assigned_to_vehicle = None

    def park_vehicle(self, vehicle: Vehicle) -> bool:
        """
        Assigns a vehicle to this spot if it's free and the types match.
        Returns True on success, False otherwise.
        """
        if not self.is_occupied and self.spot_type == vehicle.get_vehicle_type():
            self.is_occupied = True
            self.assigned_to_vehicle = vehicle
            vehicle.parked_at = self
            return True
        return False

    def unpark_vehicle(self) -> Vehicle | None:
        """
        Frees up the parking spot.
        Returns the unparked vehicle object, or None if the spot was already free.
        """
        if self.is_occupied:
            self.is_occupied = False
            vehicle = self.assigned_to_vehicle
            self.assigned_to_vehicle = None
            if vehicle:
                vehicle.parked_at = None
            return vehicle
        return None

    def get_spot_status(self) -> str:
        """Returns the current status of the spot as a string."""
        return "Occupied" if self.is_occupied else "Free"

    def get_spot_id(self) -> str:
        """Returns the unique ID of the spot."""
        return self.spot_id

class ParkingFloor:
    """
    Manages all the parking spots on a single floor.
    It's responsible for finding a free spot for a specific vehicle type.
    """
    def __init__(self, floor_number: int, spot_layout: dict):
        self.floor_number = floor_number
        self.spots = self._create_spots(spot_layout)

    def _create_spots(self, spot_layout: dict) -> dict:
        """
        Internal method to create all the parking spots for the floor
        based on a given layout configuration.
        """
        spots = {}
        for spot_type, count in spot_layout.items():
            spots[spot_type] = [
                ParkingSpot(f"{self.floor_number}-{spot_type.name[0]}-{i+1}", spot_type)
                for i in range(count)
            ]
        return spots

    def find_free_spot(self, vehicle_type: VehicleType) -> ParkingSpot | None:
        """
        Iterates through spots of a given type to find the first available one.
        Returns the free spot object or None if no spots are available.
        """
        if vehicle_type in self.spots:
            for spot in self.spots[vehicle_type]:
                if not spot.is_occupied:
                    return spot
        return None

    def park_vehicle(self, vehicle: Vehicle) -> ParkingSpot | None:
        """
        Finds a free spot on this floor and parks the vehicle.
        Returns the parked spot object or None on failure.
        """
        free_spot = self.find_free_spot(vehicle.get_vehicle_type())
        if free_spot:
            free_spot.park_vehicle(vehicle)
            return free_spot
        return None

class Ticket:
    """
    Represents a parking ticket. It stores information about a single
    parking session, including entry/exit times.
    """
    def __init__(self, ticket_id: str, license_plate: str, entry_time: datetime.datetime):
        self.ticket_id = ticket_id
        self.license_plate = license_plate
        self.entry_time = entry_time
        self.exit_time = None

    def set_exit_time(self, exit_time: datetime.datetime):
        """Sets the exit time for the ticket."""
        self.exit_time = exit_time

    def get_license_plate(self) -> str:
        """Returns the license plate associated with the ticket."""
        return self.license_plate

    def get_duration_minutes(self) -> float:
        """Calculates the parking duration in minutes."""
        if not self.exit_time:
            return 0
        duration = self.exit_time - self.entry_time
        return duration.total_seconds() / 60

class PaymentTerminal:
    """
    Calculates the parking fee based on the duration of the parking session.
    """
    def __init__(self, hourly_rate: float):
        self.hourly_rate = hourly_rate
        self.minute_rate = hourly_rate / 60

    def calculate_fee(self, ticket: Ticket) -> float:
        """
        Calculates the total fee, rounding up to the nearest minute.
        """
        duration_minutes = ticket.get_duration_minutes()
        minutes_to_charge = math.ceil(duration_minutes)
        return minutes_to_charge * self.minute_rate

class ParkingLot:
    """
    The main controller class for the entire parking system.
    It manages multiple floors, issues tickets, and handles the
    parking and unparking process.
    """
    def __init__(self, num_floors: int, floor_layout: dict):
        self.floors = [ParkingFloor(i, floor_layout) for i in range(num_floors)]
        self.active_tickets = {}  # Stores tickets by ticket_id

    def park_vehicle(self, vehicle: Vehicle) -> Ticket | None:
        """
        Finds an available spot across all floors and parks the vehicle.
        Issues a new ticket and returns it on success.
        """
        for floor in self.floors:
            spot = floor.park_vehicle(vehicle)
            if spot:
                ticket_id = str(uuid.uuid4())
                entry_time = datetime.datetime.now()
                ticket = Ticket(ticket_id, vehicle.get_license_plate(), entry_time)
                self.active_tickets[ticket_id] = ticket
                print(f"Vehicle {vehicle.get_license_plate()} parked at spot {spot.get_spot_id()} on floor {floor.floor_number}.")
                print(f"Ticket issued: {ticket_id}. Entry Time: {entry_time.strftime('%Y-%m-%d %H:%M:%S')}")
                return ticket
        print(f"Sorry, no available spots for vehicle {vehicle.get_license_plate()}.")
        return None

    def unpark_vehicle(self, ticket_id: str) -> bool:
        """
        Processes a ticket to unpark a vehicle, calculate the fee,
        and free up the spot.
        Returns True on successful unparking, False otherwise.
        """
        if ticket_id not in self.active_tickets:
            print("Invalid ticket ID.")
            return False

        ticket = self.active_tickets[ticket_id]
        license_plate = ticket.get_license_plate()
        
        # Find the vehicle and unpark it
        vehicle_to_unpark = None
        for floor in self.floors:
            for spot_type in floor.spots:
                for spot in floor.spots[spot_type]:
                    if spot.is_occupied and spot.assigned_to_vehicle.get_license_plate() == license_plate:
                        vehicle_to_unpark = spot.assigned_to_vehicle
                        floor.unpark_vehicle(vehicle_to_unpark)
                        break
                if vehicle_to_unpark:
                    break
            if vehicle_to_unpark:
                break
        
        if vehicle_to_unpark:
            exit_time = datetime.datetime.now()
            ticket.set_exit_time(exit_time)
            
            # Use a payment terminal to calculate the fee
            payment_terminal = PaymentTerminal(hourly_rate=10)
            fee = payment_terminal.calculate_fee(ticket)
            
            del self.active_tickets[ticket_id]
            print(f"Vehicle {license_plate} unparked successfully.")
            print(f"Parking Duration: {ticket.get_duration_minutes():.2f} minutes.")
            print(f"Total fee: ${fee:.2f}")
            return True
        
        print(f"Could not find vehicle with license plate {license_plate} to unpark.")
        return False

# --- Main Demonstration of the System ---
if __name__ == "__main__":
    # Define the layout for each floor: 10 cars, 5 motorcycles, 2 trucks per floor.
    # This layout is consistent across all floors in this example.
    floor_layout = {
        VehicleType.CAR: 10,
        VehicleType.MOTORCYCLE: 5,
        VehicleType.TRUCK: 2
    }

    # Create a parking lot with 3 floors using the defined layout
    print("--- Initializing Parking Lot ---")
    my_parking_lot = ParkingLot(num_floors=3, floor_layout=floor_layout)
    print("Parking lot with 3 floors created.\n")

    # --- Simulate parking several vehicles ---
    print("--- Parking Vehicles ---")
    car1 = Car("ABC-123")
    ticket1 = my_parking_lot.park_vehicle(car1)

    car2 = Car("XYZ-456")
    ticket2 = my_parking_lot.park_vehicle(car2)

    truck1 = Truck("TRK-789")
    ticket3 = my_parking_lot.park_vehicle(truck1)

    motorcycle1 = Motorcycle("M-111")
    ticket4 = my_parking_lot.park_vehicle(motorcycle1)
    
    # --- Simulate unparking a car after some time ---
    import time
    if ticket1:
        print("\n--- Waiting for 10 seconds to simulate parking duration ---")
        time.sleep(10)
        
        print(f"\n--- Unparking vehicle with ticket ID: {ticket1.ticket_id} ---")
        my_parking_lot.unpark_vehicle(ticket1.ticket_id)
    
    # --- Attempt to park a vehicle of a type that has no spots left (for demonstration) ---
    # This example assumes the layout is small, so we can fill up a spot type
    print("\n--- Parking more cars to fill up spots ---")
    cars_to_park = [Car(f"CAR-{i}") for i in range(1, 31)] # 3 floors * 10 cars/floor = 30 spots
    for car in cars_to_park:
        my_parking_lot.park_vehicle(car)
        
    print("\n--- Attempting to park one more car beyond capacity ---")
    car_overflow = Car("FULL-PARKING")
    my_parking_lot.park_vehicle(car_overflow)
