class BzwError(Exception):
    """Base of all errors of this library."""


class InvalidValueError(BzwError, ValueError):
    """A parameter has a wrong type or value, or contradicts another one."""


class DuplicateNameError(BzwError, ValueError):
    """Two different definitions of a kind, or two teleporters, share a name."""


class BrokenLinkError(BzwError, ValueError):
    """A link leads from or to a teleporter that does not exist."""


class MissingBaseError(BzwError, ValueError):
    """A team has players but no base in capture the flag."""
