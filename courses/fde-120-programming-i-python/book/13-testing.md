# Testing with pytest

> A test is a claim about behaviour, written so a machine can check it. The value is not catching bugs today; it is being able to change the code tomorrow.

You have already run test suites in the labs. This chapter is about writing them: what to test, how to structure a test, and how to avoid the two failure modes — a suite that tests nothing, and a suite that breaks every time you refactor.

## The smallest useful test

```python
# test_mean.py
from stats import mean

def test_mean_of_numbers():
    assert mean([2.0, 4.0]) == 3.0

def test_mean_of_empty_is_none():
    assert mean([]) is None
```

Run with `python -m pytest -q`. pytest finds files named `test_*.py`, functions named `test_*`, runs them, and reports failures with the values that differed.

No classes, no setup, no framework ceremony. That is the appeal: a test is a function with an assertion.

## Arrange, act, assert

```python
def test_rejects_negative_amount():
    # arrange
    row = {"region": "EU", "amount": "-5"}

    # act
    result = parse_row(row)

    # assert
    assert result.error is not None
    assert "negative" in result.error
```

The three blocks make a test readable in five seconds. When a test is hard to arrange, that is information about the production code: too many dependencies, too much global state.

## What to test

Test **behaviour**, not implementation. The questions:

1. What must be true for a caller? (the contract)
2. What are the edges? empty, one, many, duplicates, zero, negative, unicode, maximum.
3. What are the failure modes? bad input, missing file, timeout, malformed response.
4. What was the bug? Every bug fix gets a test that fails before the fix and passes after.

```python
def test_parse_line_ignores_banner():
    assert parse_line("=== log starts ===") is None

def test_parse_line_handles_extra_field():
    row = parse_line("2026-11-22T09:12:03Z INFO payments 12ms user=ada extra")
    assert row["service"] == "payments"
```

Do not test getters, framework behaviour, or the standard library. Those tests cost maintenance and catch nothing.

## Parametrisation

```python
import pytest

@pytest.mark.parametrize(
    "text, expected",
    [
        ("80", 80),
        (" 80 ", 80),
        ("65535", 65535),
    ],
)
def test_parse_port_ok(text, expected):
    assert parse_port(text) == expected

@pytest.mark.parametrize("text", ["", "http", "70000", "-1", "80.5"])
def test_parse_port_bad(text):
    with pytest.raises(ValueError):
        parse_port(text)
```

One test function, many cases, and a failure report that names the case. This is how you test a boundary without writing twenty functions.

## Exceptions

```python
with pytest.raises(ValueError, match="out of range"):
    parse_port("70000")
```

`match` is a regex against the message. Asserting the message keeps it honest and stops the test passing for the wrong reason; asserting nothing but the type is acceptable when the message is not part of the contract.

## Fixtures: shared setup, explicit

```python
import pytest

@pytest.fixture
def sales_csv(tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text("id,region,amount\n1,EU,10\n2,US,20\n", encoding="utf-8")
    return path

def test_loads_two_rows(sales_csv):
    rows, rejects = load_rows(sales_csv)
    assert len(rows) == 2
    assert rejects == []
```

`tmp_path` is built in: a fresh temporary directory per test. Fixtures are explicit arguments, so a reader sees exactly what a test depends on.

Scope: `function` (default) gives a fresh fixture per test; `session` shares one, which is faster and dangerous if the fixture is mutable. Prefer function scope until speed demands otherwise.

## Testing files, clocks and networks

Three dependencies make tests flaky: the filesystem, the clock, the network.

- **Filesystem** — use `tmp_path`, never the real project directory.
- **Clock** — inject `now` as an argument or a callable default (`def at(now=None): now = now or datetime.now(timezone.utc)`), or use `freezegun` later.
- **Network** — inject a session (chapter 12). Never call a real API in a test.

```python
def test_report_uses_given_time(tmp_path):
    report = build_report(rows=[], now=datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert report["generated"] == "2026-01-01T00:00:00+00:00"
```

That test is deterministic and runs in microseconds. The version that calls `datetime.now()` cannot assert anything.

## Test structure that scales

```
tests/
  test_parse.py
  test_summarise.py
  test_cli.py
  fixtures/
    messy.csv
    clean.csv
```

- One test module per production module.
- Shared fixtures in `conftest.py` at the package root.
- A `tests/fixtures/` directory for input files, small enough to read.
- Tests named for the behaviour: `test_rejects_row_with_unknown_region`, not `test_parse_3`.

## What a good failure looks like

```
________________________________ test_parse_port_bad[70000] ________________________________

text = '70000'

    def test_parse_port_bad(text):
        with pytest.raises(ValueError):
>           parse_port(text)
E           Failed: DID NOT RAISE <class 'ValueError'>

tests/test_parse.py:14: Failed
```

The failure names the case, shows the input, and says what was expected. That is the standard: if a failure leaves you guessing, the test is not doing its job.

## Coverage, honestly

```bash
python -m pytest --cov=. --cov-report=term-missing
```

Coverage tells you what code ran, not what behaviour is verified. 100% coverage with no assertions is worthless; 70% coverage concentrated on the risky paths is valuable. Use it to find untested branches, never as a target to game.

The useful question is: "which line could be wrong without any test failing?" That is where the bugs will be.

## Testing the CLI

```python
from logparse.cli import main

def test_missing_file_returns_66(tmp_path, capsys):
    code = main([str(tmp_path / "absent.csv")])
    captured = capsys.readouterr()
    assert code == 66
    assert "no such file" in captured.err
    assert captured.out == ""
```

Testing `main` as a function (rather than spawning a subprocess) is fast and covers the exit code and the stream separation. Spawn a subprocess only when you need to test the shebang, the executable bit, or real process behaviour.

## The discipline

- **Write the test after the bug, before the fix.** A failing test you wrote first proves it tests the right thing.
- **Never delete a test to make the suite pass.** Fix the cause, or change the test and say why.
- **Keep tests fast.** Seconds, not minutes. Slow suites get skipped.
- **One reason to fail per test.** A test with five assertions about five behaviours is five tests wearing a coat.

:::practice "Test the loader"
Write tests for the `load_rows` function from chapter 8:

1. clean file returns all rows, no rejects;
2. missing column raises `ValueError` naming the column;
3. bad amount goes to rejects with the right line number;
4. BOM in the header is stripped;
5. empty file returns `([], [])`.

Run them against a deliberately broken implementation (delete one line of validation) and paste the failure. The failure is the deliverable, not the passing run.
:::

## What good looks like

A good suite is fast, deterministic, and readable as documentation of the contract. It tests edges and failures, names behaviours, and uses fixtures for setup. It fails for one reason at a time, and its failures tell you what to do.

The professional measure: after a refactor, the suite still passes without changes — because it tested behaviour, not structure.

:::resources
WATCH | Testing with pytest — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+testing+pytest | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
