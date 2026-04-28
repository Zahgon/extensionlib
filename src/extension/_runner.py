from __future__ import annotations

import sys
from copy import deepcopy
from typing import TYPE_CHECKING, Generator

from extension.constants import ENTRY_POINT_GROUP
from extension.utils import get_env_option, normalize_relative_path

if sys.version_info >= (3, 8):
    from importlib.metadata import Distribution, EntryPoint
else:
    from importlib_metadata import Distribution, EntryPoint

if TYPE_CHECKING:
    from extension.interface import ExtensionModules


class BuilderCache:
    def __init__(self) -> None:
        self.__resolver = Distribution.discover()
        self.__builders: dict[str, type[ExtensionModules]] = {}
        self.__seen: dict[str, EntryPoint] = {}
        self.__search_exhausted = False

    def get(self, name: str) -> type[ExtensionModules] | None:
        if name in self.__builders:
            return self.__builders[name]
        elif name in self.__seen:
            builder = self.__seen.pop(name).load()
            self.__builders[name] = builder
            return builder
        elif self.__search_exhausted:
            return None

        for distribution in self.__resolver:
            builder = None
            for entry_point in distribution.entry_points:
                if entry_point.group != ENTRY_POINT_GROUP:
                    continue
                elif entry_point.name == name:
                    builder = entry_point.load()
                else:
                    self.__seen.setdefault(entry_point.name, entry_point)

            if builder is not None:
                self.__builders[name] = builder
                return builder

        self.__search_exhausted = True
        return None

    def __getitem__(self, item: str) -> type[ExtensionModules]:
        self.get(item)
        return self.__builders[item]

    def __contains__(self, item: str) -> bool:
        return self.get(item) is not None


class Config:
    def __init__(self, builder_name: str, config: dict) -> None:
        config = deepcopy(config)

        # Extract runner configuration
        self.enable_by_default = config.pop('enable-by-default', True)

        self.builder_name = builder_name
        self.builder_config = config

    def enabled(self) -> bool:
        pass


class BuildRunner:
    def __init__(self, root: str, metadata: dict) -> None:
        """
        Args:
            root: The project's root directory.
            metadata: The [PEP 621][] project metadata.
        """
        self.__root = root
        self.__metadata = metadata
        self.__builders = BuilderCache()

    @property
    def root(self) -> str:
        pass

    @property
    def metadata(self) -> dict:
        pass

    @property
    def builders(self) -> BuilderCache:
        pass

    def inputs(self) -> list[str]:
        """
        Returns:
            The complete list of builder [`inputs`][extension.interface.ExtensionModules.inputs].
        """
        pass

    def outputs(self) -> list[str]:
        """
        Returns:
            The complete list of builder [`outputs`][extension.interface.ExtensionModules.outputs].
        """
        pass

    def generate_inputs(self, data: dict) -> None:
        """
        Args:
            data: Options specific to source distributions.
        """
        pass

    def generate_outputs(self, data: dict) -> None:
        """
        Args:
            data: Options specific to built distributions.
        """
        pass

    def get_builders(self) -> Generator[ExtensionModules, None, None]:
        pass
