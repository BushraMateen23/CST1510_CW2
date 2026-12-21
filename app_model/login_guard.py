class LoginGuard:
    """Remembers how many wrong passwords were typed for each username."""

    def __init__(self, max_attempts=3):
        self.max_attempts = max_attempts
        self.failures = {}                      # username -> number of wrong passwords so far

    def _key(self, username):
        """Capital letters and spaces must not let someone start the count again."""
        return username.strip().lower()

    def is_locked(self, username):
        """True once the username has used up all its attempts."""
        return self.failures.get(self._key(username), 0) >= self.max_attempts

    def record_failure(self, username):
        """Add one wrong password for this username."""
        key = self._key(username)
        self.failures[key] = self.failures.get(key, 0) + 1

    def attempts_left(self, username):
        """How many more tries this username has."""
        used = self.failures.get(self._key(username), 0)
        return max(self.max_attempts - used, 0)

    def reset(self, username):
        """Start the count again (used after a correct login)."""
        self.failures[self._key(username)] = 0
