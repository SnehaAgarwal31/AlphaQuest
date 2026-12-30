
import random
import string
from pathlib import Path

from logic.dictionary import check_word


# Locate the word list
WORD_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "words.txt"
)


def load_words():
    """Load and clean the local English word list."""

    with open(WORD_FILE, "r", encoding="utf-8") as file:
        words = {
            line.strip().lower()
            for line in file
            if line.strip().isalpha()
            and 3 <= len(line.strip()) <= 15
        }

    return list(words)


def generate_letter():
    """Generate one random uppercase alphabet."""

    return random.choice(string.ascii_uppercase)


def generate_letters(words):
    """
    Select a starting and ending letter pair
    that has at least five possible answers.
    """

    pairs = {}

    for word in words:
        pair = (word[0], word[-1])

        if pair not in pairs:
            pairs[pair] = []

        pairs[pair].append(word)

    valid_pairs = [
        pair
        for pair, matching_words in pairs.items()
        if len(matching_words) >= 5
    ]

    if not valid_pairs:
        raise ValueError(
            "No letter pair has at least five answers."
        )

    start, end = random.choice(valid_pairs)

    return start.upper(), end.upper()


def get_matching_words(words, start, end):
    """Find words matching the selected letters."""

    return [
        word for word in words
        if word.startswith(start.lower())
        and word.endswith(end.lower())
    ]


def validate_word(word, start, end):

    word = word.strip().lower()

    if len(word) < 3:
        return False

    if not word.isalpha():
        return False

    if not (
        word.startswith(start.lower())
        and word.endswith(end.lower())
    ):
        return False

    return check_word(word)

def get_suggestions(words, start, end):
    """Return five possible answers."""

    matching_words = get_matching_words(
        words, start, end
    )

    return random.sample(matching_words, 5)


