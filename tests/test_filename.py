from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from bzw import Bzw


class TestFilename(TestCase):
    def test_numbered_copy_preserves_directory_and_stem(self) -> None:
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "maps.bzw.backup"
            folder.mkdir()
            original = folder / "demo.bzw.v2.bzw"
            original.write_text("original")
            (folder / "demo.bzw.v2-01.bzw").touch()

            world = Bzw(str(original))
            world.comment("new map")
            world.dump()

            self.assertEqual(Path(world.filename), folder / "demo.bzw.v2-02.bzw")
            self.assertEqual(original.read_text(), "original")
            self.assertEqual((folder / "demo.bzw.v2-02.bzw").read_text(), "# new map")
