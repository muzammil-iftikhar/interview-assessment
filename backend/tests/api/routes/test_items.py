import uuid

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.models import Item, ItemCreate, ItemStatus
from tests.utils.item import create_random_item
from tests.utils.user import authentication_token_from_email, create_random_user
from tests.utils.utils import random_lower_string


def test_create_item(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": "Foo", "description": "Fighters"}
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["description"] == data["description"]
    assert "id" in content
    assert "owner_id" in content


def test_read_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == item.title
    assert content["description"] == item.description
    assert content["id"] == str(item.id)
    assert content["owner_id"] == str(item.owner_id)


def test_read_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_read_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_read_items(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    create_random_item(db)
    create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) >= 2


def test_update_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["description"] == data["description"]
    assert content["id"] == str(item.id)
    assert content["owner_id"] == str(item.owner_id)


def test_update_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_update_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
        json=data,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_delete_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.delete(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["message"] == "Item deleted successfully"


def test_delete_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.delete(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_delete_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.delete(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def _create_item(
    client: TestClient,
    headers: dict[str, str],
    *,
    tags: list[str],
    title: str | None = None,
    status: str | None = None,
    assigned: str | None = None,
) -> dict:
    data: dict = {
        "title": title or random_lower_string(),
        "description": "Tagged item",
        "tags": tags,
    }
    if status is not None:
        data["status"] = status
    if assigned is not None:
        data["assigned"] = assigned
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json=data,
    )
    assert response.status_code == 200
    return response.json()


def test_create_item_with_tags(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    tags = [f"work-{uuid.uuid4().hex}", "urgent"]
    content = _create_item(client, superuser_token_headers, tags=tags)
    assert content["tags"] == tags

    stored = db.get(Item, uuid.UUID(content["id"]))
    assert stored is not None
    assert stored.tags == tags

    response = client.get(
        f"{settings.API_V1_STR}/items/{content['id']}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    assert response.json()["tags"] == tags


def test_create_item_without_tags_defaults_to_empty_list(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": random_lower_string(), "description": "No tags"}
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    assert response.json()["tags"] == []


def test_create_item_normalizes_tags(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    content = _create_item(
        client,
        superuser_token_headers,
        tags=[" work ", "Work", "", "   ", "work", "Work"],
    )
    assert content["tags"] == ["work", "Work"]


def test_update_item_replaces_and_clears_tags(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    item = _create_item(client, superuser_token_headers, tags=["old"])

    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"title": "Updated", "tags": [" b ", "b", "a", "  "]},
    )
    assert response.status_code == 200
    assert response.json()["tags"] == ["b", "a"]

    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"tags": []},
    )
    assert response.status_code == 200
    assert response.json()["tags"] == []


def test_update_item_without_tags_preserves_tags(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    tags = [f"keep-{uuid.uuid4().hex}"]
    item = _create_item(client, superuser_token_headers, tags=tags)

    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"title": "Title only"},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == "Title only"
    assert content["tags"] == tags


def test_update_item_normalizes_replacement_tags(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    item = _create_item(client, superuser_token_headers, tags=["old"])
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"tags": [" x ", "", "X", "x", "y"]},
    )
    assert response.status_code == 200
    assert response.json()["tags"] == ["x", "X", "y"]


def test_update_item_rejects_null_tags(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    tags = [f"keep-{uuid.uuid4().hex}"]
    item = _create_item(client, superuser_token_headers, tags=tags)

    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"tags": None},
    )
    assert response.status_code == 422

    response = client.get(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    assert response.json()["tags"] == tags


def test_read_items_filter_by_tag(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    tag = f"match-{uuid.uuid4().hex}"
    matching = _create_item(client, superuser_token_headers, tags=[tag, "other"])
    other = _create_item(client, superuser_token_headers, tags=["different"])

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": tag},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 1
    returned_ids = [item["id"] for item in content["data"]]
    assert returned_ids == [matching["id"]]
    assert other["id"] not in returned_ids


def test_read_items_filter_by_tag_no_match(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    _create_item(client, superuser_token_headers, tags=[f"present-{uuid.uuid4().hex}"])
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": f"missing-{uuid.uuid4().hex}"},
    )
    assert response.status_code == 200
    assert response.json() == {"data": [], "count": 0}


def test_read_items_filter_by_tag_is_case_sensitive(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    tag = f"case-{uuid.uuid4().hex}"
    _create_item(client, superuser_token_headers, tags=[tag])

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": tag.upper()},
    )
    assert response.status_code == 200
    assert response.json() == {"data": [], "count": 0}

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": f"  {tag}  "},
    )
    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["data"][0]["tags"] == [tag]


def test_read_items_filter_blank_tag_returns_unfiltered(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    tag = f"blank-{uuid.uuid4().hex}"
    item = _create_item(client, superuser_token_headers, tags=[tag])

    baseline = client.get(
        f"{settings.API_V1_STR}/items/", headers=superuser_token_headers
    )
    assert baseline.status_code == 200
    baseline_content = baseline.json()
    assert item["id"] in [i["id"] for i in baseline_content["data"]]

    for params in ({}, {"tag": ""}, {"tag": "   "}):
        response = client.get(
            f"{settings.API_V1_STR}/items/",
            headers=superuser_token_headers,
            params=params,
        )
        assert response.status_code == 200
        content = response.json()
        assert content["count"] == baseline_content["count"]
        assert [i["id"] for i in content["data"]] == [
            i["id"] for i in baseline_content["data"]
        ]


def test_read_items_filter_paginates_and_counts(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    tag = f"page-{uuid.uuid4().hex}"
    matching_ids = {
        _create_item(client, superuser_token_headers, tags=[tag])["id"]
        for _ in range(3)
    }
    _create_item(client, superuser_token_headers, tags=[f"other-{uuid.uuid4().hex}"])

    first = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": tag, "skip": 0, "limit": 2},
    )
    assert first.status_code == 200
    first_content = first.json()
    assert first_content["count"] == 3
    assert len(first_content["data"]) == 2
    first_ids = {item["id"] for item in first_content["data"]}
    assert first_ids <= matching_ids

    second = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": tag, "skip": 2, "limit": 2},
    )
    assert second.status_code == 200
    second_content = second.json()
    assert second_content["count"] == 3
    assert len(second_content["data"]) == 1
    second_ids = {item["id"] for item in second_content["data"]}
    assert second_ids <= matching_ids
    assert first_ids.isdisjoint(second_ids)
    assert first_ids | second_ids == matching_ids


def test_read_items_filter_by_tag_sql_injection_payloads(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
    db: Session,
) -> None:
    valid_tag = f"valid-{uuid.uuid4().hex}"
    own_item = _create_item(client, normal_user_token_headers, tags=[valid_tag])

    other_user = create_random_user(db)
    other_item = crud.create_item(
        session=db,
        item_in=ItemCreate(
            title=random_lower_string(), description="other owner", tags=[valid_tag]
        ),
        owner_id=other_user.id,
    )
    for payload in ("x' OR '1'='1", "x' OR 1=1 --"):
        response = client.get(
            f"{settings.API_V1_STR}/items/",
            headers=normal_user_token_headers,
            params={"tag": payload},
        )
        assert response.status_code == 200
        assert response.json() == {"data": [], "count": 0}

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=normal_user_token_headers,
        params={"tag": valid_tag},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 1
    assert [item["id"] for item in content["data"]] == [own_item["id"]]
    assert str(other_item.id) not in [item["id"] for item in content["data"]]


def test_read_items_filter_by_tag_matches_literal_metacharacters(
    client: TestClient, normal_user_token_headers: dict[str, str]
) -> None:
    payload = "x' OR '1'='1"
    item = _create_item(client, normal_user_token_headers, tags=[payload])

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=normal_user_token_headers,
        params={"tag": payload},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 1
    assert [i["id"] for i in content["data"]] == [item["id"]]


def test_read_items_filter_respects_owner_scoping(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
    superuser_token_headers: dict[str, str],
    db: Session,
) -> None:
    tag = f"scope-{uuid.uuid4().hex}"
    own_item = _create_item(client, normal_user_token_headers, tags=[tag])

    other_user = create_random_user(db)
    other_item = crud.create_item(
        session=db,
        item_in=ItemCreate(
            title=random_lower_string(), description="other owner", tags=[tag]
        ),
        owner_id=other_user.id,
    )

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=normal_user_token_headers,
        params={"tag": tag},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 1
    assert [item["id"] for item in content["data"]] == [own_item["id"]]
    assert str(other_item.id) not in [item["id"] for item in content["data"]]

    superuser_response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"tag": tag},
    )
    assert superuser_response.status_code == 200
    superuser_content = superuser_response.json()
    assert superuser_content["count"] == 2
    assert {item["id"] for item in superuser_content["data"]} == {
        own_item["id"],
        str(other_item.id),
    }


def _stored_status(db: Session, item_id: str) -> ItemStatus:
    db.expire_all()
    stored = db.get(Item, uuid.UUID(item_id))
    assert stored is not None
    return stored.status


def test_create_item_defaults_status_to_pending(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    data = {"title": random_lower_string(), "description": "No status"}
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["status"] == "pending"
    assert _stored_status(db, content["id"]) == ItemStatus.PENDING


@pytest.mark.parametrize("status", ["done", "in_progress"])
def test_create_item_with_status(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    status: str,
) -> None:
    data = {
        "title": random_lower_string(),
        "description": "With status",
        "status": status,
    }
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["status"] == status
    assert _stored_status(db, content["id"]) == status


def test_update_item_status_only(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[])
    assert item["status"] == "pending"

    for status in ("done", "in_progress"):
        response = client.put(
            f"{settings.API_V1_STR}/items/{item['id']}",
            headers=superuser_token_headers,
            json={"status": status},
        )
        assert response.status_code == 200
        content = response.json()
        assert content["status"] == status
        assert content["title"] == item["title"]
        assert _stored_status(db, item["id"]) == status

        read_response = client.get(
            f"{settings.API_V1_STR}/items/{item['id']}",
            headers=superuser_token_headers,
        )
        assert read_response.status_code == 200
        assert read_response.json()["status"] == status


def test_update_item_without_status_preserves_status(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(client, superuser_token_headers, tags=["keep"])
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"status": "in_progress"},
    )
    assert response.status_code == 200

    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"title": "Updated title", "tags": ["updated"]},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == "Updated title"
    assert content["tags"] == ["updated"]
    assert content["status"] == "in_progress"
    assert _stored_status(db, item["id"]) == ItemStatus.IN_PROGRESS


@pytest.mark.parametrize(
    "invalid_status", ["invalid", "InProgress", "DONE", "inprogress"]
)
def test_update_item_rejects_invalid_status(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    invalid_status: str,
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[])
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"status": invalid_status},
    )
    assert response.status_code == 422
    assert _stored_status(db, item["id"]) == ItemStatus.PENDING

    response = client.get(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "pending"


def test_update_item_rejects_null_status(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[])
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"status": "done"},
    )
    assert response.status_code == 200

    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"status": None},
    )
    assert response.status_code == 422
    assert _stored_status(db, item["id"]) == ItemStatus.DONE

    response = client.get(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_update_item_status_permissions(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
    db: Session,
) -> None:
    own_item = _create_item(client, normal_user_token_headers, tags=[])
    response = client.put(
        f"{settings.API_V1_STR}/items/{own_item['id']}",
        headers=normal_user_token_headers,
        json={"status": "done"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"
    assert _stored_status(db, own_item["id"]) == ItemStatus.DONE

    other_user = create_random_user(db)
    other_item = crud.create_item(
        session=db,
        item_in=ItemCreate(title=random_lower_string(), description="other owner"),
        owner_id=other_user.id,
    )
    response = client.put(
        f"{settings.API_V1_STR}/items/{other_item.id}",
        headers=normal_user_token_headers,
        json={"status": "in_progress"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"
    assert _stored_status(db, str(other_item.id)) == ItemStatus.PENDING


def _create_user_headers(client: TestClient, db: Session) -> dict[str, str]:
    user = create_random_user(db)
    return authentication_token_from_email(client=client, email=user.email, db=db)


@pytest.mark.parametrize("status", ["pending", "in_progress", "done"])
def test_read_items_filter_by_status(
    client: TestClient, db: Session, status: str
) -> None:
    headers = _create_user_headers(client, db)
    created = {
        item_status: _create_item(client, headers, tags=[], status=item_status)
        for item_status in ("pending", "in_progress", "done")
    }

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        params={"status": status},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 1
    assert [item["id"] for item in content["data"]] == [created[status]["id"]]
    assert all(item["status"] == status for item in content["data"])


@pytest.mark.parametrize("invalid_status", ["invalid", "InProgress", "DONE"])
def test_read_items_filter_rejects_invalid_status(
    client: TestClient, superuser_token_headers: dict[str, str], invalid_status: str
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"status": invalid_status},
    )
    assert response.status_code == 422


def test_read_items_omitting_status_returns_all(
    client: TestClient, db: Session
) -> None:
    headers = _create_user_headers(client, db)
    created_ids = {
        _create_item(client, headers, tags=[], status=status)["id"]
        for status in ("pending", "in_progress", "done")
    }

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 3
    assert {item["id"] for item in content["data"]} == created_ids


def test_read_items_filter_by_status_and_tag(client: TestClient, db: Session) -> None:
    headers = _create_user_headers(client, db)
    tag = f"status-tag-{uuid.uuid4().hex}"
    done_matching = _create_item(client, headers, tags=[tag], status="done")
    done_other_tag = _create_item(
        client, headers, tags=[f"other-{uuid.uuid4().hex}"], status="done"
    )
    pending_matching = _create_item(client, headers, tags=[tag], status="pending")

    combined = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        params={"status": "done", "tag": tag},
    )
    assert combined.status_code == 200
    combined_content = combined.json()
    assert combined_content["count"] == 1
    assert [item["id"] for item in combined_content["data"]] == [done_matching["id"]]

    tag_only = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        params={"tag": tag},
    )
    assert tag_only.status_code == 200
    tag_only_content = tag_only.json()
    assert tag_only_content["count"] == 2
    assert {item["id"] for item in tag_only_content["data"]} == {
        done_matching["id"],
        pending_matching["id"],
    }
    assert done_other_tag["id"] not in {item["id"] for item in tag_only_content["data"]}

    status_only = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        params={"status": "done"},
    )
    assert status_only.status_code == 200
    status_only_content = status_only.json()
    assert status_only_content["count"] == 2
    assert {item["id"] for item in status_only_content["data"]} == {
        done_matching["id"],
        done_other_tag["id"],
    }
    assert pending_matching["id"] not in {
        item["id"] for item in status_only_content["data"]
    }


def test_read_items_filter_by_status_respects_owner_scoping(
    client: TestClient, db: Session
) -> None:
    own_headers = _create_user_headers(client, db)
    other_headers = _create_user_headers(client, db)
    own_done = _create_item(client, own_headers, tags=[], status="done")
    own_pending = _create_item(client, own_headers, tags=[], status="pending")
    other_done = _create_item(client, other_headers, tags=[], status="done")

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=own_headers,
        params={"status": "done"},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == 1
    returned_ids = [item["id"] for item in content["data"]]
    assert returned_ids == [own_done["id"]]
    assert other_done["id"] not in returned_ids
    assert own_pending["id"] not in returned_ids


def test_read_items_filter_by_status_superuser_scoping(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
) -> None:
    baseline = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"status": "done", "limit": 1000},
    )
    assert baseline.status_code == 200
    baseline_content = baseline.json()
    baseline_ids = {item["id"] for item in baseline_content["data"]}

    first_headers = _create_user_headers(client, db)
    second_headers = _create_user_headers(client, db)
    first_done = _create_item(client, first_headers, tags=[], status="done")
    second_done = _create_item(client, second_headers, tags=[], status="done")
    pending = _create_item(client, first_headers, tags=[], status="pending")

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"status": "done", "limit": 1000},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["count"] == baseline_content["count"] + 2
    returned_ids = {item["id"] for item in content["data"]}
    assert returned_ids == baseline_ids | {first_done["id"], second_done["id"]}
    assert pending["id"] not in returned_ids
    assert all(item["status"] == "done" for item in content["data"])


def test_read_items_filter_by_status_paginates_and_counts(
    client: TestClient, db: Session
) -> None:
    headers = _create_user_headers(client, db)
    done_ids = {
        _create_item(client, headers, tags=[], status="done")["id"] for _ in range(3)
    }
    pending = _create_item(client, headers, tags=[], status="pending")

    first = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        params={"status": "done", "skip": 0, "limit": 2},
    )
    assert first.status_code == 200
    first_content = first.json()
    assert first_content["count"] == 3
    assert len(first_content["data"]) == 2
    first_ids = {item["id"] for item in first_content["data"]}
    assert first_ids <= done_ids

    second = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        params={"status": "done", "skip": 2, "limit": 2},
    )
    assert second.status_code == 200
    second_content = second.json()
    assert second_content["count"] == 3
    assert len(second_content["data"]) == 1
    second_ids = {item["id"] for item in second_content["data"]}
    assert second_ids <= done_ids
    assert first_ids.isdisjoint(second_ids)
    assert first_ids | second_ids == done_ids
    assert pending["id"] not in first_ids | second_ids


def _stored_assigned(db: Session, item_id: str) -> str:
    db.expire_all()
    stored = db.get(Item, uuid.UUID(item_id))
    assert stored is not None
    return stored.assigned


def test_create_item_defaults_assigned_to_empty(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    data = {"title": random_lower_string(), "description": "No assigned"}
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["assigned"] == ""
    assert _stored_assigned(db, content["id"]) == ""

    read_response = client.get(
        f"{settings.API_V1_STR}/items/{content['id']}",
        headers=superuser_token_headers,
    )
    assert read_response.status_code == 200
    assert read_response.json()["assigned"] == ""


def test_create_item_trims_assigned(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    content = _create_item(
        client, superuser_token_headers, tags=[], assigned="  Alice  "
    )
    assert content["assigned"] == "Alice"
    assert _stored_assigned(db, content["id"]) == "Alice"

    read_response = client.get(
        f"{settings.API_V1_STR}/items/{content['id']}",
        headers=superuser_token_headers,
    )
    assert read_response.status_code == 200
    assert read_response.json()["assigned"] == "Alice"


@pytest.mark.parametrize("assigned", ["", "   ", "\t\n"])
def test_create_item_normalizes_empty_assigned(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    assigned: str,
) -> None:
    content = _create_item(client, superuser_token_headers, tags=[], assigned=assigned)
    assert content["assigned"] == ""
    assert _stored_assigned(db, content["id"]) == ""


def test_create_item_rejects_null_assigned(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    baseline = client.get(
        f"{settings.API_V1_STR}/items/", headers=superuser_token_headers
    )
    assert baseline.status_code == 200
    baseline_count = baseline.json()["count"]

    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json={
            "title": random_lower_string(),
            "description": "Null assigned",
            "assigned": None,
        },
    )
    assert response.status_code == 422

    after = client.get(f"{settings.API_V1_STR}/items/", headers=superuser_token_headers)
    assert after.status_code == 200
    assert after.json()["count"] == baseline_count


def test_create_item_assigned_max_length(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    max_value = "a" * 255
    content = _create_item(
        client,
        superuser_token_headers,
        tags=[],
        assigned=f"  {max_value}  ",
    )
    assert content["assigned"] == max_value
    assert _stored_assigned(db, content["id"]) == max_value

    too_long = "b" * 256
    padded_too_long = "  " + "b" * 256 + "  "
    for invalid in (too_long, padded_too_long):
        response = client.post(
            f"{settings.API_V1_STR}/items/",
            headers=superuser_token_headers,
            json={
                "title": random_lower_string(),
                "description": "Too long",
                "assigned": invalid,
            },
        )
        assert response.status_code == 422


def test_update_item_trims_assigned_and_persists(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[], assigned="Alice")
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"assigned": "  Carol  "},
    )
    assert response.status_code == 200
    assert response.json()["assigned"] == "Carol"
    assert _stored_assigned(db, item["id"]) == "Carol"

    read_response = client.get(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
    )
    assert read_response.status_code == 200
    assert read_response.json()["assigned"] == "Carol"


def test_update_item_without_assigned_preserves_assigned(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(
        client, superuser_token_headers, tags=["keep"], assigned="Alice"
    )
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={
            "title": "Updated title",
            "tags": ["updated"],
            "status": "in_progress",
        },
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == "Updated title"
    assert content["tags"] == ["updated"]
    assert content["status"] == "in_progress"
    assert content["assigned"] == "Alice"
    assert _stored_assigned(db, item["id"]) == "Alice"


@pytest.mark.parametrize("cleared", ["", "   ", "\t\n"])
def test_update_item_clears_assigned(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    cleared: str,
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[], assigned="Alice")
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"assigned": cleared},
    )
    assert response.status_code == 200
    assert response.json()["assigned"] == ""
    assert _stored_assigned(db, item["id"]) == ""

    read_response = client.get(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
    )
    assert read_response.status_code == 200
    assert read_response.json()["assigned"] == ""


def test_update_item_rejects_null_assigned(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[], assigned="Alice")
    response = client.put(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
        json={"assigned": None},
    )
    assert response.status_code == 422
    assert _stored_assigned(db, item["id"]) == "Alice"

    read_response = client.get(
        f"{settings.API_V1_STR}/items/{item['id']}",
        headers=superuser_token_headers,
    )
    assert read_response.status_code == 200
    assert read_response.json()["assigned"] == "Alice"


def test_update_item_rejects_over_length_assigned(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = _create_item(client, superuser_token_headers, tags=[], assigned="Alice")
    too_long = "c" * 256
    padded_too_long = "  " + "c" * 256 + "  "
    for invalid in (too_long, padded_too_long):
        response = client.put(
            f"{settings.API_V1_STR}/items/{item['id']}",
            headers=superuser_token_headers,
            json={"assigned": invalid},
        )
        assert response.status_code == 422
        assert _stored_assigned(db, item["id"]) == "Alice"

        read_response = client.get(
            f"{settings.API_V1_STR}/items/{item['id']}",
            headers=superuser_token_headers,
        )
        assert read_response.status_code == 200
        assert read_response.json()["assigned"] == "Alice"


def test_update_item_assigned_permissions(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
    db: Session,
) -> None:
    own_item = _create_item(
        client, normal_user_token_headers, tags=[], assigned="Alice"
    )
    response = client.put(
        f"{settings.API_V1_STR}/items/{own_item['id']}",
        headers=normal_user_token_headers,
        json={"assigned": "  Bob  "},
    )
    assert response.status_code == 200
    assert response.json()["assigned"] == "Bob"
    assert _stored_assigned(db, own_item["id"]) == "Bob"

    other_user = create_random_user(db)
    other_item = crud.create_item(
        session=db,
        item_in=ItemCreate(
            title=random_lower_string(),
            description="other owner",
            assigned="Other",
        ),
        owner_id=other_user.id,
    )

    response = client.put(
        f"{settings.API_V1_STR}/items/{other_item.id}",
        headers=normal_user_token_headers,
        json={"assigned": "Hacked"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Not enough permissions"
    assert _stored_assigned(db, str(other_item.id)) == "Other"

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 200
    returned_ids = [item["id"] for item in response.json()["data"]]
    assert own_item["id"] in returned_ids
    assert str(other_item.id) not in returned_ids
