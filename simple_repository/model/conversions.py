# Copyright (C) 2023, CERN
# This software is distributed under the terms of the MIT
# licence, copied verbatim in the file "LICENSE".
# In applying this license, CERN does not waive the privileges and immunities
# granted to it by virtue of its status as Intergovernmental Organization
# or submit itself to any jurisdiction.

"""
Helpers to move between simple-repository API versions.

The only conversion direction currently needed is **downgrade** -- when a
:class:`~.components.merged.MergedRepository` (or similar) combines pages
that report different API versions, the result has to come out at the
lowest common version, which means dropping fields that were added later.

Upgrade helpers (e.g. ``v1_0 -> v1_1``) require extra information that is
not present on the source object (PEP-700 makes ``size`` mandatory; you
have to provide it from somewhere) and so are deliberately not provided
here -- callers that genuinely need to widen a value should construct the
target type explicitly.
"""

from __future__ import annotations

from . import v1_0, v1_1
from .common import Files, Meta


def downgrade_file_1_1_to_1_0(file: v1_1.File) -> v1_0.File:
    """Drop PEP-700-only fields (``size``, ``upload_time``)."""
    return v1_0.File(
        filename=file.filename,
        url=file.url,
        hashes=file.hashes,
        requires_python=file.requires_python,
        dist_info_metadata=file.dist_info_metadata,
        gpg_sig=file.gpg_sig,
        yanked=file.yanked,
        private_metadata=file.private_metadata,
    )


def downgrade_project_detail_1_1_to_1_0(
    project: v1_1.ProjectDetail,
) -> v1_0.ProjectDetail:
    """Drop PEP-700-only fields (``versions``) and downgrade each contained file.

    The ``meta.api_version`` is rewritten to ``"1.0"``; ``meta.private_metadata``
    is preserved verbatim.
    """
    return v1_0.ProjectDetail(
        meta=Meta(
            api_version="1.0",
            private_metadata=project.meta.private_metadata,
        ),
        name=project.name,
        files=Files(tuple(downgrade_file_1_1_to_1_0(f) for f in project.files)),
        private_metadata=project.private_metadata,
    )
