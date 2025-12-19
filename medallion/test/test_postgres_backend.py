import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from medallion.backends.postgres_backend import (
    APIRoot, Base, Collection, Manifest, Object, PostgresBackend, Status
)

# Replace with a test-specific database URI
TEST_DATABASE_URI = "postgresql://test_user:password@localhost:5432/test_medallion"


@pytest.fixture(scope="module")
def backend():
    engine = create_engine(TEST_DATABASE_URI)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    with open("medallion/test/data/default_data.json", "r") as f:
        data = json.load(f)

    for api_root_name, api_root_data in data.items():
        if api_root_name == "/discovery":
            continue

        api_root = APIRoot(
            id=api_root_name,
            url=f"/{api_root_name}/",
            title=api_root_data["information"]["title"],
            description=api_root_data["information"]["description"],
            versions=api_root_data["information"]["versions"],
            max_content_length=api_root_data["information"]["max_content_length"],
        )
        session.add(api_root)

        for collection_data in api_root_data.get("collections", []):
            collection = Collection(
                id=collection_data["id"],
                api_root_id=api_root.id,
                title=collection_data["title"],
                description=collection_data.get("description"),
                alias=collection_data.get("alias"),
                can_read=collection_data["can_read"],
                can_write=collection_data["can_write"],
                media_types=collection_data["media_types"],
            )
            session.add(collection)

            for obj_data in collection_data.get("objects", []):
                obj = Object(
                    id=obj_data["id"],
                    collection_id=collection.id,
                    object=obj_data,
                    version=obj_data["modified"],
                    spec_version=obj_data["spec_version"],
                )
                session.add(obj)

            for manifest_data in collection_data.get("manifest", []):
                manifest = Manifest(
                    id=manifest_data["id"],
                    object_id=manifest_data["id"],
                    date_added=manifest_data["date_added"],
                    version=manifest_data["version"],
                    media_type=manifest_data["media_type"],
                )
                session.add(manifest)

        for status_data in api_root_data.get("status", []):
            status = Status(
                id=status_data["id"],
                api_root_id=api_root.id,
                status=status_data,
            )
            session.add(status)

    session.commit()

    backend = PostgresBackend(uri=TEST_DATABASE_URI)
    yield backend

    Base.metadata.drop_all(engine)


def test_get_api_root_information(backend):
    info = backend.get_api_root_information("api1")
    assert info["title"] == "General STIX 2.1 Collections"


def test_get_collections(backend):
    collections = backend.get_collections("trustgroup1")
    assert len(collections["collections"]) == 5


def test_get_object(backend):
    obj, _ = backend.get_object(
        "trustgroup1",
        "91a7b528-80eb-42ed-a74d-c6fbd5a26116",
        "indicator--cd981c25-8042-4166-8945-51178443bdac",
        {},
        [],
        1,
    )
    assert obj["objects"][0]["id"] == "indicator--cd981c25-8042-4166-8945-51178443bdac"
