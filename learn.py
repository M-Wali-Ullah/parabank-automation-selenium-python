# 1. CLASS: The Blueprint
# The 'Car' class is the blueprint/design that defines what every car object will be and do.
class Car:

    # 2. METHOD: The Constructor (__init__)
    # This is a special method called a constructor. It runs immediately when a new object is created.
    # It sets up the initial state (attributes/data) of the new car.
    # 'self' is ALWAYS the first parameter; it refers to the SPECIFIC new object (car) being built.
    def __init__(self, color, year):
        
        # ATTRIBUTES: Data specific to the object
        # self.color and self.year are attributes (data) unique to THIS car instance.
        # 'self' allows us to attach the color and year to the individual car object.
        self.color = color 
        self.year = year
    
    # 3. METHOD: An Action
    # This is a regular method that defines an action (behavior) the car can perform.
    # It takes 'self' as the first parameter, meaning it requires a specific car object to run.
    def honk(self):
        
        # 'self' is used here to access the specific car's data (self.color and self.year).
        # This is how the method knows if it's the "Red" car or the "Blue" car doing the honking.
        print(f"The {self.color} car from {self.year} honks! BEEP!")
        
        
# --- Creating Objects (Instances) ---

# 4. OBJECT 1 (Instance)
# We create the first concrete car (an object) from the 'Car' blueprint.
# The values ("Red", 2024) are passed to the __init__ method (where 'self' becomes 'my_car').
my_car = Car("Red", 2024)

# 5. OBJECT 2 (Instance)
# We create a second, separate concrete car object.
# The values ("Blue", 2023) are passed to the __init__ method (where 'self' becomes 'friends_car').
friends_car = Car("Blue", 2023)


# --- Calling Methods on Objects ---

# 6. CALLING A METHOD
# We tell the 'my_car' object to perform the 'honk' action.
# Python implicitly passes 'my_car' as the 'self' argument to the honk method.
print("\nMy car action:")
my_car.honk() 

# 7. CALLING A METHOD ON A DIFFERENT OBJECT
# We tell the 'friends_car' object to perform the 'honk' action.
# Python implicitly passes 'friends_car' as the 'self' argument this time.
print("\nFriend's car action:")
friends_car.honk() 

# 8. ACCESSING ATTRIBUTES (Data) DIRECTLY
# We can access the data stored on the specific object directly.
print(f"\nAccessing my car's year: {my_car.year}")
print(f"Accessing friend's car's color: {friends_car.color}")