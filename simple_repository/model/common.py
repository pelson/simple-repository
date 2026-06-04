# Copyright (C) 2023, CERN
# This software is distributed under the terms of the MIT
# licence, copied verbatim in the file "LICENSE".
# In applying this license, CERN does not waive the privileges and immunities
# granted to it by virtue of its status as Intergovernmental Organization
# or submit itself to any jurisdiction.

"""
Version-agnostic model types shared across all simple repository API versions.

The per-version file and project-page shapes live in sibling modules
(``v1_0``, ``v1_1``, ...). This module collects the types that are identical
regardless of API version: ``Meta``, ``ProjectList`` and friends, the
resource hierarchy, and the request/response plumbing.
"""

from __future__ import annotations

import dataclasses
import pathlib
import typing

import packaging.utils

from .._frozen_json import JSONMapping
from .._private_metadata import PrivateMetadataMapping as PrivateMetadataMapping
from .._typing_compat import Protocol, TypedDict

T = typing.TypeVar("T")


# ``T`` is invariant (the default), and ``Files`` deliberately does NOT
# inherit from ``typing.Sequence`` -- both choices keep ``Files[v1_3.File]``
# and ``Files[v1_1.File]`` as unrelated types, so files of the wrong version
# cannot be inserted into a ``ProjectDetail`` of an earlier version.
@dataclasses.dataclass(frozen=True, init=False)
class Files(typing.Generic[T]):
    """An immutable, ordered collection of files."""

    _items: typing.Tuple[T, ...] = ()

    def __init__(self, items: typing.Iterable[T] = ()) -> None:
        object.__setattr__(self, "_items", tuple(items))

    def __iter__(self) -> typing.Iterator[T]:
        return iter(self._items)

    def __getitem__(self, index: int) -> T:
        return self._items[index]

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item: object) -> bool:
        return item in self._items


@dataclasses.dataclass(frozen=True)
class Meta:
    """Responses metadata defined in PEP-629:
    https://peps.python.org/pep-0629/
    """

    api_version: str

    # PEP-700: Keys (at any level) with a leading underscore are reserved as private for
    # index server use. No future standard will assign a meaning to any such key.
    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()


@dataclasses.dataclass(frozen=True)
class ProjectListElement:
    name: str  # not necessarily normalized.

    # PEP-700: Keys (at any level) with a leading underscore are reserved as private for
    # index server use. No future standard will assign a meaning to any such key.
    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()

    @property
    def normalized_name(self) -> str:
        return packaging.utils.canonicalize_name(self.name)


@dataclasses.dataclass(frozen=True)
class ProjectList:
    """Model of the project list as described in PEP-691"""

    meta: Meta
    projects: typing.FrozenSet[ProjectListElement]

    # PEP-700: Keys (at any level) with a leading underscore are reserved as private for
    # index server use. No future standard will assign a meaning to any such key.
    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()


@dataclasses.dataclass(frozen=True)
class RequestContext:
    context: JSONMapping

    def __init__(
        self,
        context: typing.Union[
            JSONMapping,
            typing.Mapping[str, typing.Any],
        ] = JSONMapping(),
    ) -> None:
        if not isinstance(context, JSONMapping):
            context = JSONMapping.from_any_mapping(context)
        object.__setattr__(self, "context", context)


class Context(TypedDict, total=False):
    etag: str


class Resource(Protocol):
    context: Context
    # If this attribute is set to False, cache components will ignore this resource
    to_cache: bool


@dataclasses.dataclass(frozen=True)
class LocalResource(Resource):
    path: pathlib.Path
    context: Context = dataclasses.field(default_factory=lambda: Context())
    to_cache: bool = dataclasses.field(default=True)


@dataclasses.dataclass(frozen=True)
class HttpResource(Resource):
    url: str
    context: Context = dataclasses.field(default_factory=lambda: Context())
    to_cache: bool = dataclasses.field(default=True)


@dataclasses.dataclass(frozen=True)
class TextResource(Resource):
    text: str
    context: Context = dataclasses.field(default_factory=lambda: Context())
    to_cache: bool = dataclasses.field(default=True)


class NotModified(Exception):
    """
    Exception to be used if the requested resource
    is not changed with respect to the request ETag.
    """
