from __future__ import annotations

from sys import stderr
from typing import TYPE_CHECKING, Any

import confuse

from .util.deprecation import deprecate_imports

if TYPE_CHECKING:
    from .logging import Logger

__version__ = "2.15.0"
__author__ = "Adrian Sampson <adrian@radbox.org>"


def __getattr__(name: str) -> Any:
    """Handle deprecated imports."""
    return deprecate_imports(
        __name__, {"art": "beetsplug._utils", "vfs": "beetsplug._utils"}, name
    )


class IncludeLazyConfig(confuse.LazyConfig):
    """A version of Confuse's LazyConfig that also merges in data from
    YAML files specified in an `include` setting.
    """

    def read(self, user: bool = True, defaults: bool = True) -> None:
        super().read(user, defaults)
        self._read_includes()

    def read_overlay(self, filename: str) -> None:
        """Add a file on top of the current configuration, followed by the files
        in its own `include` setting.
        """
        self.set_file(filename)
        # Without this check, `include` would resolve to the setting of a file
        # below, and its includes would end up on top of this one.
        if "include" in self.sources[0]:
            self._read_includes()

    def _read_includes(self) -> None:
        try:
            # Resolve all names first, since an included file may itself have
            # an `include` setting, which is not followed.
            filenames = [v.as_filename() for v in self["include"].sequence()]
            for filename in filenames:
                self.set_file(filename)
        except confuse.NotFoundError:
            pass
        except confuse.ConfigReadError as err:
            stderr.write(f"configuration `import` failed: {err.reason}")

    def log_sources(self, log: Logger) -> None:
        """Log all configuration sources in priority order."""

        log.debug("configuration sources (highest → lowest priority):")
        # skip first source as it is always the root source/empty
        for source in self.sources[1:]:
            log.debug(
                "{} {}", type(source).__name__, getattr(source, "filename", "")
            )


config = IncludeLazyConfig("beets", __name__)
