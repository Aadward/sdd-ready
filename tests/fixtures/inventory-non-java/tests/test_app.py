from src.app import greeting


def test_greeting() -> None:
    assert greeting("world") == "Hello, world!"
