"""Selection-rule tests for the product matcher.

The parsing suite in test_agent_parsing.py covers the happy paths. These cover
the tie-breaking rules in find_product_in_message: the longest product name
wins, a name split across the message still matches, spec numbers match
regardless of the unit they carry, and an empty message never matches.
"""

from backend.agent.product_matcher import find_product_in_message


PHONES = [
    {"id": 1, "name": "Honor 2", "ram": "8GB", "storage": "128GB"},
    {"id": 2, "name": "Honor 200", "ram": "12GB", "storage": "256GB"},
]

PHONES_WITH_SPECS = [
    {
        "id": 3,
        "name": "Galaxy S23 Ultra",
        "ram": "12GB",
        "storage": "512GB",
        "processor": "Snapdragon 8 Gen 2",
    },
    {
        "id": 4,
        "name": "Redmi Note 13",
        "ram": "8GB",
        "storage": "128GB",
        "processor": "Snapdragon 685",
    },
]


def test_longest_product_name_wins_over_a_shorter_prefix():
    matched = find_product_in_message("بكام Honor 200 النهاردة؟", PHONES)
    assert matched is not None
    assert matched["id"] == 2


def test_name_tokens_match_even_when_the_word_order_differs():
    matched = find_product_in_message("عايز galaxy ultra s23", PHONES_WITH_SPECS)
    assert matched is not None
    assert matched["id"] == 3


NUMBER_SPECS = [
    {"id": 5, "name": "Infinix Hot 40", "ram": "8GB", "storage": "128GB"},
    {"id": 6, "name": "Tecno Spark 20", "ram": "4GB", "storage": "64GB"},
]


def test_spec_number_matches_without_the_unit():
    # A bare "8" in the message has to reach the "8GB" spec field.
    matched = find_product_in_message("فيه موبايل رام 8؟", NUMBER_SPECS)
    assert matched is not None
    assert matched["id"] == 5


def test_empty_message_returns_none():
    assert find_product_in_message("", PHONES_WITH_SPECS) is None
    assert find_product_in_message("   ", PHONES_WITH_SPECS) is None


def test_message_without_a_known_product_returns_none():
    assert find_product_in_message("عايز جراب وشاحن", PHONES_WITH_SPECS) is None

PROCESSOR_SPECS = [
    {"id": 7, "name": "Galaxy S23 Ultra", "ram": "12GB", "processor": "Snapdragon 8 Gen 2"},
    {"id": 8, "name": "Redmi Note 13", "ram": "8GB", "processor": "Snapdragon 685"},
]


def test_a_processor_model_number_does_not_beat_the_ram_asked_for():
    # "8" only appears inside the Galaxy's processor name, so it must not win
    # over the phone that actually has 8GB of RAM.
    matched = find_product_in_message("عايز موبايل رام 8", PROCESSOR_SPECS)
    assert matched is not None
    assert matched["id"] == 8


def test_a_processor_name_in_the_message_still_matches():
    matched = find_product_in_message("عايز حاجة بمعالج snapdragon 685", PROCESSOR_SPECS)
    assert matched is not None
    assert matched["id"] == 8
