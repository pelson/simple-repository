# Copyright (C) 2023, CERN
# This software is distributed under the terms of the MIT
# licence, copied verbatim in the file "LICENSE".
# In applying this license, CERN does not waive the privileges and immunities
# granted to it by virtue of its status as Intergovernmental Organization
# or submit itself to any jurisdiction.

"""
Models to represent a Simple package index.

The package is organised in three layers:

* :mod:`.common` -- types that are independent of the simple repository API
  version (``Meta``, ``ProjectList``, ``Resource`` and friends).
* :mod:`._versions` -- per-version ``File`` and ``ProjectDetail`` definitions,
  with version-suffixed names (``File_1_0``, ``ProjectDetail_1_1`` ...).
* :mod:`.v1_0`, :mod:`.v1_1`, ... -- thin re-export modules that surface the
  suffixed types under unsuffixed names, so consumers can write
  ``model.v1_1.ProjectDetail`` and so on.

At the top of this package, ``File`` and ``ProjectDetail`` are the union
of every supported API version. Code that works regardless of version
takes these; code that needs version-specific fields (e.g. ``size``,
``versions``) narrows via ``isinstance`` against the concrete class.
"""

from __future__ import annotations

import typing

from .._private_metadata import PrivateMetadataMapping as PrivateMetadataMapping
from . import latest as latest
from . import v1_0 as v1_0
from . import v1_1 as v1_1
from .common import (
    Context as Context,
)
from .common import (
    Files as Files,
)
from .common import (
    HttpResource as HttpResource,
)
from .common import (
    LocalResource as LocalResource,
)
from .common import (
    Meta as Meta,
)
from .common import (
    NotModified as NotModified,
)
from .common import (
    ProjectList as ProjectList,
)
from .common import (
    ProjectListElement as ProjectListElement,
)
from .common import (
    RequestContext as RequestContext,
)
from .common import (
    Resource as Resource,
)
from .common import (
    TextResource as TextResource,
)

# Union of every supported v1.x File / ProjectDetail. Add v1_2, v1_3, ...
# as those classes land. ``v2`` and beyond will get their own unions.
File = typing.Union[v1_0.File, v1_1.File]
ProjectDetail = typing.Union[v1_0.ProjectDetail, v1_1.ProjectDetail]
