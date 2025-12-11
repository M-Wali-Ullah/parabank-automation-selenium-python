class Contractor:
    # 1. THE SINGLE CONSTRUCTOR METHOD
    # This method runs once to set up the initial object (the specific contractor and their project).
    def __init__(self, name, project_type):
        self.name = name          # Attribute: The contractor's name
        self.project_type = project_type # Attribute: The type of project (e.g., "Deck" or "House")
        self.status = "Planning"  # Attribute: Initial status
        print(f"{self.name} is starting a new {self.project_type} project.")

    # 2. METHOD 1: Action (Updates the object's status)
    # This method performs a specific action related to the object (the contractor).
    def start_work(self):
        # It uses 'self' to access and change the status of THIS specific project.
        self.status = "In Progress"
        print(f"{self.name} has moved the {self.project_type} project to: {self.status}")

    # 3. METHOD 2: Another Action (A read-only operation)
    # This method provides information about the object.
    def give_update(self):
        # It uses 'self' to report the current status of THIS project.
        print(f"Project Update: The {self.project_type} is currently in the '{self.status}' phase.")

    # 4. METHOD 3: A Final Action
    def finalize_project(self):
        self.status = "Completed"
        print(f"🎉 {self.name} has finished the {self.project_type} project! Status: {self.status}")


# Creating two separate Contractor objects
deck_builder = Contractor("Alice", "Deck")
home_builder = Contractor("Bob", "Custom Home")

print("-" * 20)

# Alice's project lifecycle:
deck_builder.give_update()     # Uses Method 2 (Planning)
deck_builder.start_work()      # Uses Method 1 (In Progress)
deck_builder.give_update()     # Uses Method 2 (In Progress)

print("-" * 20)

# Bob's project lifecycle:
home_builder.give_update()     # Uses Method 2 (Planning)
home_builder.finalize_project() # Uses Method 3 (Completed)
home_builder.give_update()     # Uses Method 2 (Completed)