"""Terminal Hangman game: guess the hidden word within 6 wrong attempts."""
import os
import random

MAX_MISTAKES = 6
WORD_FILE = "words.txt"

# Used only if words.txt is not found
BACKUP_WORDS = [
    "python", "computer", "keyboard", "program", "network", "variable",
    "function", "science", "library", "student", "monitor", "internet",
]

# STAGES[n] is the drawing shown after n wrong guesses
STAGES = [
    r"""
  +---+
  |   |
      |
      |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
      |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========""",
    r"""
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========""",
]


def load_words():
    """Read words from words.txt (next to this script), else use the backup list."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), WORD_FILE)
    try:
        with open(path, encoding="utf-8") as file:
            words = [line.strip().lower() for line in file]
    except OSError:
        return BACKUP_WORDS

    # Keep only real-looking words: letters only, 5 to 10 characters
    words = [w for w in words if w.isascii() and w.isalpha() and 5 <= len(w) <= 10]
    return words or BACKUP_WORDS


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def masked_word(word, correct):
    return " ".join(letter.upper() if letter in correct else "_" for letter in word)


def show_board(word, correct, wrong, message):
    clear_screen()
    print("=== HANGMAN ===")
    print(STAGES[len(wrong)])
    print("\nWord:", masked_word(word, correct))
    print("Wrong letters:", " ".join(sorted(wrong)).upper() or "-")
    print("Attempts left:", MAX_MISTAKES - len(wrong))
    if message:
        print("\n" + message)


def get_guess(guessed):
    """Ask until the user types one new letter. Invalid or repeated input costs nothing."""
    while True:
        guess = input("\nGuess a letter: ").strip().lower()
        if len(guess) != 1 or not (guess.isascii() and guess.isalpha()):
            print("Please type a single letter (A-Z).")
        elif guess in guessed:
            print(f"You already guessed '{guess.upper()}'. No penalty, try another.")
        else:
            return guess


def play_round(words):
    word = random.choice(words)
    correct = set()
    wrong = set()
    message = ""

    while len(wrong) < MAX_MISTAKES and not set(word) <= correct:
        show_board(word, correct, wrong, message)
        guess = get_guess(correct | wrong)

        if guess in word:
            correct.add(guess)
            message = f"Good guess! '{guess.upper()}' is in the word."
        else:
            wrong.add(guess)
            message = f"Sorry, '{guess.upper()}' is not in the word."

    show_board(word, correct, wrong, "")
    print("\n" + "*" * 30)
    if set(word) <= correct:
        print("  VICTORY! You guessed it.")
    else:
        print("  DEFEAT! You ran out of attempts.")
    print(f"  The word was: {word.upper()}")
    print("*" * 30)


def main():
    words = load_words()
    try:
        while True:
            play_round(words)
            if input("\nPlay again? (y/n): ").strip().lower() != "y":
                break
    except (KeyboardInterrupt, EOFError):
        print()
    print("Thanks for playing!")


if __name__ == "__main__":
    main()
