import sys
from importlib.resources import files

from bzw import Box, World

assert files("bzw").joinpath("py.typed").is_file()

world = World(name="smoke")
world.add(Box(position=(0, 0, 0), size=(10, 10, 10)))
world.write(sys.argv[1])
