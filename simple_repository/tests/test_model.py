# Copyright (C) 2023, CERN
# This software is distributed under the terms of the MIT
# licence, copied verbatim in the file "LICENSE".
# In applying this license, CERN does not waive the privileges and immunities
# granted to it by virtue of its status as Intergovernmental Organization
# or submit itself to any jurisdiction.

from __future__ import annotations

import dataclasses

import pytest

from .. import model


def test_ProjectListElement__normalized_name() -> None:
    prj = model.ProjectListElement("some-.name")
    assert prj.normalized_name == "some-name"


def test_ProjectDetail_1_0__normalized_name() -> None:
    project_detail = model.v1_0.ProjectDetail(
        meta=model.Meta("1.0"),
        name="Project",
        files=(),
    )
    assert project_detail._normalized_name == "project"


def test_ProjectDetail_1_0__accepts_tuple_files() -> None:
    f = model.v1_0.File(filename="pippozzo", url="url", hashes={})
    pd = model.v1_0.ProjectDetail(
        meta=model.Meta("1.0"),
        name="pippo",
        files=(f,),
    )
    assert isinstance(pd.files, model.Files)
    assert list(pd.files) == [f]


def test_ProjectDetail_1_1__accepts_tuple_files() -> None:
    f = model.v1_1.File(filename="pippo-1.0.tar.gz", url="u", hashes={}, size=1)
    pd = model.v1_1.ProjectDetail(
        meta=model.Meta("1.1"),
        name="pippo",
        files=(f,),
        versions=frozenset({"1.0"}),
    )
    assert isinstance(pd.files, model.Files)
    assert pd.versions == {"1.0"}


def test_File_1_1__requires_size() -> None:
    with pytest.raises(TypeError):
        # ``size`` is required by PEP-700.
        model.v1_1.File(filename="pippozzo", url="url", hashes={})  # type: ignore[call-arg]


def test_File_1_0__arbitrary_private_metadata() -> None:
    file = model.v1_0.File(
        filename="pippo",
        url="url",
        hashes={},
        private_metadata=model.PrivateMetadataMapping(dict(_foo="bar")),
    )
    assert dict(file.private_metadata) == {"_foo": "bar"}
    new_file = dataclasses.replace(file, filename="bar")
    assert dict(new_file.private_metadata) == {"_foo": "bar"}


def test_File_1_0__eq__private_metadata() -> None:
    file = model.v1_0.File(
        filename="pippo",
        url="url",
        hashes={},
        private_metadata=model.PrivateMetadataMapping(dict(_foo="bar")),
    )
    file2 = model.v1_0.File(filename="pippo", url="url", hashes={})
    assert file != file2
    assert file == file


@pytest.mark.xfail(strict=True)
def test_File_1_0__hash__private_metadata() -> None:
    file = model.v1_0.File(
        filename="pippo",
        url="url",
        hashes={},
        private_metadata=model.PrivateMetadataMapping(dict(_foo="bar")),
    )
    file2 = model.v1_0.File(filename="pippo", url="url", hashes={})
    assert hash(file) != hash(file2)


@pytest.mark.xfail(strict=True)
def test_File_1_0__hash() -> None:
    file = model.v1_0.File(filename="pippo", url="url", hashes={})
    # File should be hashable (frozen=True), but ``hashes`` is a dict today.
    hash(file)
