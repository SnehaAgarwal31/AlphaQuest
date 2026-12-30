
import requests

API_URL = "https://api.opendictionary.dev/api/v2/entries/en/{}"


def check_word(word):
    """
    Returns:
        True  - word exists
        False - word does not exist
        None  - API/network error
    """

    word = word.strip().lower()

    if not word or not word.isalpha():
        return False

    try:
        response = requests.get(
            API_URL.format(word),
            timeout=5
        )

        if response.status_code == 200:
            return True

        if response.status_code == 404:
            return False

        return None

    except requests.RequestException:
        return None
