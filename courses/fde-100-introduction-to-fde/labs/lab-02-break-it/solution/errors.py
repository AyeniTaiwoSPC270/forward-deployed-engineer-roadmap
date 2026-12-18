"""Reference solution for Lab 2: six failures, none handled.

The lab forbids try/except here. Each function is meant to fail when called; the
point is that the learner can name the failure on sight.
"""


def missing_name():
    return undefined_variable_that_does_not_exist


def bad_types():
    return "five" + 5


def missing_key():
    prices = {"rice": 1500}
    return prices["beans"]


def missing_file():
    with open("this_file_does_not_exist.csv", encoding="utf-8") as fh:
        return fh.read()


def divide_by_zero():
    return 1 / 0


def wrong_answer(a, b):
    # deliberately wrong: the caller expects a + b
    return a - b
