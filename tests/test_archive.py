from app.archive import WINDOW_SECONDS, RecentWindow


def test_observe_does_not_crash_when_window_rotates_without_samples() -> None:
    window = RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None

    # Ротація збігається з третім викликом, коли нове вікно ще порожнє.
    window._started -= WINDOW_SECONDS
    assert window.observe(30) is None
