import random
import string

# Lists for generating passwords in format: adjective + animal + @ + numbers
ADJECTIVES = [
    "red", "blue", "green", "bright", "dark", "swift", "bold", "clever", "wise", "wild",
    "fierce", "gentle", "strong", "quick", "brave", "calm", "eager", "happy", "lucky", "mighty",
    "noble", "proud", "sharp", "smart", "tough", "warm", "cool", "fast", "free", "grand",
    "keen", "live", "pure", "rare", "safe", "tall", "vast", "wide", "young", "agile"
]

ANIMALS = [
    "tiger", "lion", "eagle", "wolf", "bear", "fox", "hawk", "deer", "rabbit", "horse",
    "dolphin", "shark", "whale", "falcon", "leopard", "jaguar", "panther", "cheetah", "lynx", "puma",
    "otter", "badger", "beaver", "squirrel", "raccoon", "mongoose", "meerkat", "ferret", "weasel", "stoat",
    "gazelle", "antelope", "buffalo", "rhino", "hippo", "elephant", "giraffe", "zebra", "kangaroo", "koala"
]

def generate_password() -> str:
    """
    Generate a password in format: adjective + animal + @ + 4_digit_number
    Example: redTiger@8742
    """
    adjective = random.choice(ADJECTIVES)
    animal = random.choice(ANIMALS)
    numbers = ''.join(random.choices(string.digits, k=4))
    
    # Capitalize first letter of animal
    animal = animal.capitalize()
    
    return f"{adjective}{animal}@{numbers}"

def generate_multiple_passwords(count: int = 5) -> list[str]:
    """
    Generate multiple password options
    """
    return [generate_password() for _ in range(count)]

if __name__ == "__main__":
    # Test the password generator
    print("Sample passwords:")
    for i, password in enumerate(generate_multiple_passwords(10), 1):
        print(f"{i:2d}. {password}")
