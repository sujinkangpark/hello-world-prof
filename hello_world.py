# My first Hello World program!
# This is a comment - it helps explain what the code does

# The print() function displays text on the screen
print("Hello, World!")
print()

# Ask for the user's name and greet them personally
# input() waits for the user to type something and press Enter
name = input("What's your name? ")
print(f"Nice to meet you, {name}! 👋")
print()

# Show the current date and time
# We "import" a module to use code that Python provides
from datetime import datetime
now = datetime.now()
print(f"By the way, it's currently {now.strftime('%A, %B %d, %Y')} at {now.strftime('%I:%M %p')}.")
print()
print("Happy coding! 🚀")
