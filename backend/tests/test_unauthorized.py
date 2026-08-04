import pytest


# Parameterized unauthorized access tests for all protected endpoints.
# Each tuple: (method, path, json_body)
PROTECTED_ENDPOINTS = [
    ("get", "/api/users/me", None),
    ("get", "/api/roles", None),
    ("get", "/api/departments/tree", None),
    ("get", "/api/categories", None),
    ("post", "/api/categories", {"name": "x", "code": "X"}),
    ("put", "/api/categories/1", {"name": "x"}),
    ("delete", "/api/categories/1", None),
    ("get", "/api/announcements", None),
    ("post", "/api/announcements", {"title": "x", "content": "x", "category_id": 1}),
    ("get", "/api/announcements/1", None),
    ("post", "/api/read-records/1/read", None),
    ("get", "/api/audit-logs", None),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("method,path,body", PROTECTED_ENDPOINTS)
async def test_unauthenticated_401(client, method, path, body):
    if method == "get":
        r = await client.get(path)
    elif method == "post":
        r = await client.post(path, json=body)
    elif method == "put":
        r = await client.put(path, json=body)
    elif method == "delete":
        r = await client.delete(path)
    else:
        pytest.fail(f"Unsupported method: {method}")

    assert r.status_code == 401
