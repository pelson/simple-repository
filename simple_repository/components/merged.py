# Copyright (C) 2023, CERN
# This software is distributed under the terms of the MIT
# licence, copied verbatim in the file "LICENSE".
# In applying this license, CERN does not waive the privileges and immunities
# granted to it by virtue of its status as Intergovernmental Organization
# or submit itself to any jurisdiction.

from __future__ import annotations

import asyncio
import typing

from .. import errors, model
from .._typing_compat import override
from ..model import conversions
from . import priority_selected


class MergedRepository(priority_selected.PrioritySelectedProjectsRepository):
    """
    Represents a merged view of all the given (unsorted) repositories

    NOTICE: The MergedRepository is combining the given repositories without
            giving exclusivity of a source of a specific package to any particular
            repositories. As a result, this implementation is vulnerable to
            dependency confusion. There are cases where this behaviour is desirable
            hence its existence, but if you are unsure of those reasons, consider
            using the :class:`PrioritySelectedProjectsRepository` instead.
    """

    @override
    async def get_project_page(
        self,
        project_name: str,
        *,
        request_context: typing.Optional[model.RequestContext] = None,
    ) -> model.ProjectDetail:
        """Retrieves a project page for the specified normalized project name
        by searching through the grouped list of sources and blending them together.
        """
        results: typing.List[
            typing.Union[
                BaseException,
                model.ProjectDetail,
            ]
        ] = await asyncio.gather(
            *(
                source.get_project_page(
                    project_name,
                    request_context=request_context,
                )
                for source in self.sources
            ),
            return_exceptions=True,
        )

        project_pages: typing.List[model.ProjectDetail] = []
        for result in results:
            if isinstance(result, BaseException):
                if not isinstance(result, errors.PackageNotFoundError):
                    raise result
            else:
                project_pages.append(result)

        if not project_pages:
            raise errors.PackageNotFoundError(
                package_name=project_name,
            )

        # If we only have one resulting project page, bring it through verbatim,
        # and avoid the cost of having to compute the common metadata.
        if len(project_pages) == 1:
            return project_pages[0]

        # Downgrade the API version to the lowest available, since the missing
        # fields cannot be invented when upgrading a v1.0 page to v1.1.
        if any(isinstance(page, model.v1_0.ProjectDetail) for page in project_pages):
            normalised = [
                conversions.downgrade_project_detail_1_1_to_1_0(page)
                if isinstance(page, model.v1_1.ProjectDetail)
                else page
                for page in project_pages
            ]
            return self._merge_v1_0(normalised)
        else:
            return self._merge_v1_1(
                typing.cast(
                    typing.List[model.v1_1.ProjectDetail],
                    project_pages,
                ),
            )

    @staticmethod
    def _merge_private_metadata(
        pages: typing.Sequence[model.ProjectDetail],
    ) -> model.PrivateMetadataMapping:
        merged: typing.Dict[str, typing.Any] = {}
        for page in reversed(pages):
            merged.update(page.private_metadata)
        return model.PrivateMetadataMapping.from_any_mapping(merged)

    @typing.overload
    @staticmethod
    def _dedupe_files(
        pages: typing.Iterable[model.v1_0.ProjectDetail],
    ) -> typing.Tuple[model.v1_0.File, ...]: ...

    @typing.overload
    @staticmethod
    def _dedupe_files(
        pages: typing.Iterable[model.v1_1.ProjectDetail],
    ) -> typing.Tuple[model.v1_1.File, ...]: ...

    @staticmethod
    def _dedupe_files(
        pages: typing.Iterable[model.ProjectDetail],
    ) -> typing.Tuple[model.File, ...]:
        """First-seen-wins dedup by ``filename``."""
        seen: typing.Dict[str, model.File] = {}
        for page in pages:
            for file in page.files:
                seen.setdefault(file.filename, file)
        return tuple(seen.values())

    def _merge_v1_0(
        self,
        pages: typing.Sequence[model.v1_0.ProjectDetail],
    ) -> model.v1_0.ProjectDetail:
        return model.v1_0.ProjectDetail(
            meta=model.Meta("1.0"),
            name=pages[0].name,
            files=model.Files(self._dedupe_files(pages)),
            private_metadata=self._merge_private_metadata(pages),
        )

    def _merge_v1_1(
        self,
        pages: typing.Sequence[model.v1_1.ProjectDetail],
    ) -> model.v1_1.ProjectDetail:
        all_versions: typing.FrozenSet[str] = frozenset().union(
            *(page.versions for page in pages),
        )
        return model.v1_1.ProjectDetail(
            meta=model.Meta("1.1"),
            name=pages[0].name,
            files=model.Files(self._dedupe_files(pages)),
            versions=all_versions,
            private_metadata=self._merge_private_metadata(pages),
        )

    @override
    async def get_resource(
        self,
        project_name: str,
        resource_name: str,
        *,
        request_context: typing.Optional[model.RequestContext] = None,
    ) -> model.Resource:
        """
        Retrieves a resource from any source that has it.
        """
        project_found = False
        for source in self.sources:
            try:
                return await source.get_resource(
                    project_name,
                    resource_name,
                    request_context=request_context,
                )
            except errors.PackageNotFoundError:
                # Try the next source
                continue
            except errors.ResourceUnavailable:
                project_found = True
                # Try the next source
                continue

        # No source has the resource
        if not project_found:
            raise errors.PackageNotFoundError(project_name)
        else:
            raise errors.ResourceUnavailable(resource_name)
