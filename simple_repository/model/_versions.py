# Copyright (C) 2023, CERN
# This software is distributed under the terms of the MIT
# licence, copied verbatim in the file "LICENSE".
# In applying this license, CERN does not waive the privileges and immunities
# granted to it by virtue of its status as Intergovernmental Organization
# or submit itself to any jurisdiction.

"""
Per-API-version ``File`` and ``ProjectDetail`` definitions.

Each PEP that touches the project-page or file shape gets its own pair of
classes, named with a ``_X_Y`` suffix corresponding to the simple repository
API version it implements. The ``vX_Y`` submodules re-export these under
unsuffixed names for ergonomic access.

Cross-version inheritance is intentionally avoided -- the classes are
siblings even where the shape is identical (see :class:`File_1_0` vs
:class:`File_1_1`). Combined with :class:`~.common.Files` being invariant in
its element type, this keeps the version of a ``File`` and the version of
its containing ``ProjectDetail`` locked together at the type-checker level.

Essential reading (in PEP-number order):

 * https://peps.python.org/pep-0503/  (html simple index, v1.0 baseline)
 * https://peps.python.org/pep-0629/  (simple index versioning)
 * https://peps.python.org/pep-0691/  (json simple index, v1.0)
 * https://peps.python.org/pep-0592/  (yank, v1.0)
 * https://peps.python.org/pep-0658/  (metadata files, v1.0)
 * https://peps.python.org/pep-0700/  (size + upload-time + versions, v1.1)
"""

from __future__ import annotations

import dataclasses
from datetime import datetime
import typing

import packaging.utils

from .._private_metadata import PrivateMetadataMapping
from .common import Files, Meta

# ---------------------------------------------------------------------------
# v1.0 -- PEP-691 baseline
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class File_1_0:
    """Simple representation of a distribution file, as defined in PEP-691."""

    filename: str
    url: str

    # PEP-592: A dictionary mapping a hash name to a hex encoded digest of the file.
    # PEP-592: Limited to a len() of 1 in HTML.
    hashes: typing.Dict[str, str]
    requires_python: typing.Optional[str] = None

    # PEP-691: An optional key that indicates that metadata for this file is available.
    # PEP-691: Where this is present, it MUST be either a boolean to indicate
    #          if the file has an associated metadata file, or a dictionary mapping hash
    #          names to a hex encoded digest of the metadata's hash.
    # PEP-658: The presence [in HTML] of the attribute indicates the distribution
    #          represented by the anchor tag MUST contain a Core Metadata file that
    #          will not be modified when the distribution is processed and/or installed.
    # PEP-691: Limited to a len() of 1 in HTML.
    dist_info_metadata: typing.Union[bool, typing.Dict[str, str], None] = None

    # PEP-691: An optional key that acts a boolean to indicate if the file has an
    #          associated GPG signature or not.
    gpg_sig: typing.Optional[bool] = None

    # PEP-691/592: either a boolean to indicate if the file has been yanked, or a
    #              non-empty arbitrary string to indicate the reason. The string
    #              "false" is itself a valid yank reason.
    yanked: typing.Union[bool, str, None] = None

    # PEP-700: Keys (at any level) with a leading underscore are reserved as private for
    # index server use. No future standard will assign a meaning to any such key.
    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()

    def __post_init__(self) -> None:
        if self.yanked == "":
            raise ValueError("The yanked attribute may not be an empty string")


@dataclasses.dataclass(frozen=True, init=False)
class ProjectDetail_1_0:
    """A project page as described in PEP-691 (API version 1.0)."""

    meta: Meta
    name: str
    files: Files[File_1_0]

    # PEP-700: Keys (at any level) with a leading underscore are reserved as private for
    # index server use. No future standard will assign a meaning to any such key.
    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()

    def __init__(
        self,
        meta: Meta,
        name: str,
        files: typing.Iterable[File_1_0] = (),
        private_metadata: PrivateMetadataMapping = PrivateMetadataMapping(),
    ) -> None:
        object.__setattr__(self, "meta", meta)
        object.__setattr__(self, "name", name)
        object.__setattr__(
            self,
            "files",
            files if isinstance(files, Files) else Files(files),
        )
        object.__setattr__(self, "private_metadata", private_metadata)

    @property
    def _normalized_name(self) -> str:
        return packaging.utils.canonicalize_name(self.name)


# ---------------------------------------------------------------------------
# v1.1 -- PEP-700 (size, upload-time, versions)
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class File_1_1:
    """Distribution file representation per PEP-700.

    Sibling of :class:`File_1_0`: shape is similar but ``size`` is now
    required, and ``upload_time`` is added. Inheritance is deliberately
    avoided so that ``File_1_1`` is not assignable where ``File_1_0`` is
    expected.
    """

    filename: str
    url: str
    hashes: typing.Dict[str, str]

    # PEP-700: This field is mandatory. It MUST contain an integer which is the file
    #          size in bytes.
    size: int

    requires_python: typing.Optional[str] = None
    dist_info_metadata: typing.Union[bool, typing.Dict[str, str], None] = None
    gpg_sig: typing.Optional[bool] = None
    yanked: typing.Union[bool, str, None] = None

    # PEP-700: This field is optional. If present, it MUST contain a valid ISO 8601
    #          date/time string, in the format yyyy-mm-ddThh:mm:ss.ffffffZ, which
    #          represents the time the file was uploaded to the index. As indicated by
    #          the Z suffix, the upload time MUST use the UTC timezone.
    upload_time: typing.Optional[datetime] = None

    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()

    def __post_init__(self) -> None:
        if self.yanked == "":
            raise ValueError("The yanked attribute may not be an empty string")


@dataclasses.dataclass(frozen=True, init=False)
class ProjectDetail_1_1:
    """A project page as described in PEP-700 (API version 1.1)."""

    meta: Meta
    name: str
    files: Files[File_1_1]

    # PEP-700: An additional key, versions MUST be present at the top level. This key
    #          MUST contain a list of version strings specifying all the project
    #          versions uploaded for this project.
    versions: typing.FrozenSet[str]

    private_metadata: PrivateMetadataMapping = PrivateMetadataMapping()

    def __init__(
        self,
        meta: Meta,
        name: str,
        files: typing.Iterable[File_1_1],
        versions: typing.FrozenSet[str],
        private_metadata: PrivateMetadataMapping = PrivateMetadataMapping(),
    ) -> None:
        object.__setattr__(self, "meta", meta)
        object.__setattr__(self, "name", name)
        object.__setattr__(
            self,
            "files",
            files if isinstance(files, Files) else Files(files),
        )
        object.__setattr__(self, "versions", versions)
        object.__setattr__(self, "private_metadata", private_metadata)

    @property
    def _normalized_name(self) -> str:
        return packaging.utils.canonicalize_name(self.name)
