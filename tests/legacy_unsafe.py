"""The 'before' version: an unsynchronised read-modify-write (what shared mutable state
without a lock looks like). Used only to *expose* the race in tests/test_concurrency.py."""


class UnsafeCounter:
    def __init__(self) -> None:
        self.value = 0

    def increment(self, after_read=None) -> None:
        current = self.value          # read
        if after_read is not None:    # test hook: forces the bad interleaving deterministically
            after_read()
        self.value = current + 1      # write (may overwrite another thread's update)
