import time
from enum import Enum
from collections import deque
from typing import List

# --- Enums for Elevator Status ---
class ElevatorState(Enum):
    """
    Defines the possible states of an elevator.
    """
    IDLE = 0
    MOVING_UP = 1
    MOVING_DOWN = 2

# --- Core Classes ---
class Elevator:
    """
    Represents a single elevator with its own internal logic.
    """
    def __init__(self, elevator_id: int, num_floors: int):
        self.elevator_id = elevator_id
        self.num_floors = num_floors
        self.current_floor = 1
        self.state = ElevatorState.IDLE
        # Using a deque (double-ended queue) for efficient adding/removing of floors
        self.requests = deque()
        print(f"Elevator {self.elevator_id} initialized on floor {self.current_floor}.")

    def __repr__(self) -> str:
        return f"Elevator(id={self.elevator_id}, current_floor={self.current_floor}, state={self.state.name}, requests={list(self.requests)})"

    def add_request(self, floor: int):
        """Adds a new floor request to the elevator's queue."""
        if floor not in self.requests and 1 <= floor <= self.num_floors:
            self.requests.append(floor)
            self.requests = deque(sorted(list(self.requests))) # Keep requests sorted
            print(f"Elevator {self.elevator_id}: Added request for floor {floor}. Current requests: {list(self.requests)}")

    def _move(self):
        """
        Internal method to handle the movement logic of the elevator.
        """
        if not self.requests:
            self.state = ElevatorState.IDLE
            return

        next_floor = self.requests[0]
        
        if self.current_floor < next_floor:
            self.state = ElevatorState.MOVING_UP
            print(f"Elevator {self.elevator_id}: Moving up from floor {self.current_floor} to {next_floor}...")
            time.sleep(1) # Simulate movement time
            self.current_floor += 1
        elif self.current_floor > next_floor:
            self.state = ElevatorState.MOVING_DOWN
            print(f"Elevator {self.elevator_id}: Moving down from floor {self.current_floor} to {next_floor}...")
            time.sleep(1) # Simulate movement time
            self.current_floor -= 1
        else:
            # We have arrived at the destination floor
            self.state = ElevatorState.IDLE
            print(f"Elevator {self.elevator_id}: Arrived at floor {self.current_floor}.")
            self.requests.popleft() # Remove the serviced request
            time.sleep(0.5) # Simulate door open/close time
            print(f"Elevator {self.elevator_id}: Doors opened and closed on floor {self.current_floor}.")
            
    def run(self):
        """
        The main loop for the elevator's operation. It processes requests
        until there are no more floors to visit.
        """
        while self.requests:
            self._move()
        self.state = ElevatorState.IDLE
        print(f"Elevator {self.elevator_id}: All requests serviced. Now IDLE at floor {self.current_floor}.")

class Building:
    """
    Manages all elevators in the building and handles user calls.
    It decides which elevator is best suited to respond to a request.
    """
    def __init__(self, num_elevators: int, num_floors: int):
        self.num_floors = num_floors
        self.elevators = [Elevator(i + 1, num_floors) for i in range(num_elevators)]

    def call_elevator(self, floor: int):
        """
        A user on a specific floor calls an elevator.
        This method finds the best elevator to respond.
        (A simple logic: finds the closest idle elevator, or the first available one)
        """
        if not (1 <= floor <= self.num_floors):
            print(f"Error: Floor {floor} is out of range (1-{self.num_floors}).")
            return

        print(f"\nUser on floor {floor} is calling an elevator...")
        
        # Simple dispatch logic: Find the closest idle elevator first
        best_elevator = None
        min_distance = float('inf')

        for elevator in self.elevators:
            distance = abs(elevator.current_floor - floor)
            if elevator.state == ElevatorState.IDLE and distance < min_distance:
                min_distance = distance
                best_elevator = elevator

        if best_elevator:
            print(f"Elevator {best_elevator.elevator_id} is responding to the call.")
            best_elevator.add_request(floor)
        else:
            # If no idle elevators, just add the request to the first one
            print(f"No idle elevators. Assigning request to Elevator 1.")
            self.elevators[0].add_request(floor)
            best_elevator = self.elevators[0]
        
        return best_elevator

# --- Main Demonstration of the System ---
if __name__ == "__main__":
    # Create a building with 2 elevators and 10 floors
    building = Building(num_elevators=2, num_floors=10)

    # --- Simulate user calls ---
    print("\n--- Simulating first call ---")
    elevator_1_to_call = building.call_elevator(5)
    
    print("\n--- Simulating second call while the first is moving ---")
    elevator_2_to_call = building.call_elevator(2)

    # --- Simulate a call to a floor that is already a request for an elevator ---
    print("\n--- Simulating a call to an already requested floor ---")
    elevator_3_to_call = building.call_elevator(5)

    # --- Start running the elevators ---
    print("\n--- Elevators start their operations ---")
    # In a real system, this would be a multi-threaded or event-driven loop.
    # Here, we'll just run them sequentially for demonstration.
    
    # Process the requests for the first elevator
    if elevator_1_to_call:
        print("\n--- Starting Elevator 1's run ---")
        elevator_1_to_call.run()
    
    # Process the requests for the second elevator
    if elevator_2_to_call:
        print("\n--- Starting Elevator 2's run ---")
        elevator_2_to_call.run()

    print("\n--- Simulation finished ---")
