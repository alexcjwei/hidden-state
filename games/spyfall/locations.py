"""Location data for Spyfall game."""

from models import Location


# All 28 locations from RULES.md with 7 roles each
# (Dublin Anime Meetup excluded as it only has 5 roles)
LOCATIONS: list[Location] = [
    Location(
        name="Airplane",
        roles=[
            "First Class Passenger",
            "Air Marshall",
            "Mechanic",
            "Air Hostess",
            "Co-Pilot",
            "Captain",
            "Economy Class Passenger",
        ],
    ),
    Location(
        name="Bank",
        roles=[
            "Armored Car Driver",
            "Manager",
            "Consultant",
            "Robber",
            "Security Guard",
            "Teller",
            "Customer",
        ],
    ),
    Location(
        name="Beach",
        roles=[
            "Beach Waitress",
            "Kite Surfer",
            "Lifeguard",
            "Thief",
            "Beach Photographer",
            "Ice Cream Truck Driver",
            "Beach Goer",
        ],
    ),
    Location(
        name="Cathedral",
        roles=[
            "Priest",
            "Beggar",
            "Sinner",
            "Tourist",
            "Sponsor",
            "Chorister",
            "Parishioner",
        ],
    ),
    Location(
        name="Circus Tent",
        roles=[
            "Acrobat",
            "Animal Trainer",
            "Magician",
            "Fire Eater",
            "Clown",
            "Juggler",
            "Visitor",
        ],
    ),
    Location(
        name="Corporate Party",
        roles=[
            "Entertainer",
            "Manager",
            "Unwanted Guest",
            "Owner",
            "Secretary",
            "Delivery Boy",
            "Accountant",
        ],
    ),
    Location(
        name="Crusader Army",
        roles=[
            "Monk",
            "Imprisoned Saracen",
            "Servant",
            "Bishop",
            "Squire",
            "Archer",
            "Knight",
        ],
    ),
    Location(
        name="Casino",
        roles=[
            "Bartender",
            "Head Security Guard",
            "Bouncer",
            "Manager",
            "Hustler",
            "Dealer",
            "Gambler",
        ],
    ),
    Location(
        name="Day Spa",
        roles=[
            "Stylist",
            "Masseuse",
            "Manicurist",
            "Makeup Artist",
            "Dermatologist",
            "Beautician",
            "Customer",
        ],
    ),
    Location(
        name="Embassy",
        roles=[
            "Security Guard",
            "Secretary",
            "Ambassador",
            "Tourist",
            "Refugee",
            "Diplomat",
            "Government Official",
        ],
    ),
    Location(
        name="Hospital",
        roles=[
            "Nurse",
            "Doctor",
            "Anesthesiologist",
            "Intern",
            "Therapist",
            "Surgeon",
            "Patient",
        ],
    ),
    Location(
        name="Hotel",
        roles=[
            "Doorman",
            "Security Guard",
            "Manager",
            "Housekeeper",
            "Bartender",
            "Bellman",
            "Customer",
        ],
    ),
    Location(
        name="Military Base",
        roles=[
            "Deserter",
            "Colonel",
            "Medic",
            "Sniper",
            "Officer",
            "Tank Engineer",
            "Soldier",
        ],
    ),
    Location(
        name="Movie Studio",
        roles=[
            "Stunt Man",
            "Sound Engineer",
            "Camera Man",
            "Director",
            "Costume Artist",
            "Producer",
            "Actor",
        ],
    ),
    Location(
        name="Ocean Liner",
        roles=[
            "Cook",
            "Captain",
            "Bartender",
            "Musician",
            "Waiter",
            "Mechanic",
            "Rich Passenger",
        ],
    ),
    Location(
        name="Passenger Train",
        roles=[
            "Mechanic",
            "Border Patrol",
            "Train Attendant",
            "Restaurant Chef",
            "Train Driver",
            "Stroker",
            "Passenger",
        ],
    ),
    Location(
        name="Pirate Ship",
        roles=[
            "Cook",
            "Slave",
            "Cannoneer",
            "Tied Up Prisoner",
            "Cabin Boy",
            "Brave Captain",
            "Sailor",
        ],
    ),
    Location(
        name="Polar Station",
        roles=[
            "Medic",
            "Expedition Leader",
            "Biologist",
            "Radioman",
            "Hydrologist",
            "Meteorologist",
            "Geologist",
        ],
    ),
    Location(
        name="Police Station",
        roles=[
            "Detective",
            "Lawyer",
            "Journalist",
            "Criminalist",
            "Archivist",
            "Criminal",
            "Patrol Officer",
        ],
    ),
    Location(
        name="Restaurant",
        roles=[
            "Musician",
            "Bouncer",
            "Hostess",
            "Head Chef",
            "Food Critic",
            "Waiter",
            "Customer",
        ],
    ),
    Location(
        name="School",
        roles=[
            "Gym Teacher",
            "Principal",
            "Security Guard",
            "Janitor",
            "Cafeteria Lady",
            "Maintainence Man",
            "Student",
        ],
    ),
    Location(
        name="Service Station",
        roles=[
            "Manager",
            "Tire Specialist",
            "Biker",
            "Car Owner",
            "Car Wash Operator",
            "Electrician",
            "Auto Mechanic",
        ],
    ),
    Location(
        name="Space Station",
        roles=[
            "Engineer",
            "Alien",
            "Pilot",
            "Commander",
            "Scientist",
            "Doctor",
            "Space Tourist",
        ],
    ),
    Location(
        name="Submarine",
        roles=[
            "Cook",
            "Commander",
            "Sonar Technician",
            "Electronics Technician",
            "Radioman",
            "Navigator",
            "Sailor",
        ],
    ),
    Location(
        name="Supermarket",
        roles=[
            "Cashier",
            "Butcher",
            "Janitor",
            "Security Guard",
            "Food Sample Demonstrator",
            "Shelf Stocker",
            "Customer",
        ],
    ),
    Location(
        name="Theater",
        roles=[
            "Coat Check Lady",
            "Prompter",
            "Cashier",
            "Director",
            "Actor",
            "Crew Man",
            "Audience Member",
        ],
    ),
    Location(
        name="University",
        roles=[
            "Graduate Student",
            "Professor",
            "Dean",
            "Psychologist",
            "Maintenance Man",
            "Janitor",
            "Student",
        ],
    ),
    Location(
        name="World War II Squad",
        roles=[
            "Resistance Fighter",
            "Radioman",
            "Scout",
            "Medic",
            "Cook",
            "Imprisoned Nazi",
            "Soldier",
        ],
    ),
]


def get_location(name: str) -> Location:
    """Get a location by name.

    Args:
        name: The exact name of the location (case-sensitive).

    Returns:
        The Location with the given name.

    Raises:
        ValueError: If no location with that name exists.
    """
    for loc in LOCATIONS:
        if loc.name == name:
            return loc
    raise ValueError(f"Unknown location: {name}")
