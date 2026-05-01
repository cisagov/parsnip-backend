import requests

from ..utils import BASE_URL, TestData, generate_unique_name


def _create_object_with_field():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("Field"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    return object_id, field_id


def test_until_conditionals_endpoints():
    object_id, field_id = _create_object_with_field()

    payload = {
        "condition_type": "size",
        "indicator": "length",
        "minus": 1,
    }
    create_until = requests.post(
        f"{BASE_URL}/object_fields/{field_id}/until_conditionals",
        json=payload,
    )
    assert create_until.status_code == 201
    until_id = create_until.json()["until_conditional_id"]

    list_until = requests.get(f"{BASE_URL}/object_fields/{field_id}/until_conditionals")
    assert list_until.status_code == 200
    assert list_until.json()["num_until_conditionals"] == 1

    get_until = requests.get(f"{BASE_URL}/until_conditionals/{until_id}")
    assert get_until.status_code == 200
    assert get_until.json()["until_conditional_id"] == until_id

    update_until = requests.put(
        f"{BASE_URL}/until_conditionals/{until_id}",
        json={
            "condition_type": "size",
            "indicator": "length",
            "minus": 2,
        },
    )
    assert update_until.status_code == 204

    disassociate = requests.delete(
        f"{BASE_URL}/object_fields/{field_id}/until_conditionals",
        json={"until_conditional_id": until_id},
    )
    assert disassociate.status_code == 204

    list_after = requests.get(f"{BASE_URL}/object_fields/{field_id}/until_conditionals")
    assert list_after.status_code == 200
    assert list_after.json()["num_until_conditionals"] == 0

    delete_until = requests.delete(f"{BASE_URL}/until_conditionals/{until_id}")
    assert delete_until.status_code == 200
    assert delete_until.json()["impacted_object_field_ids"] == []

    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_conditional_fields_and_tuples_endpoints():
    object_id, field_id = _create_object_with_field()

    tuple_payload = {
        "indicator": "flag",
        "operator": "==",
        "value": 1,
    }
    create_tuple = requests.post(f"{BASE_URL}/conditional_tuples", json=tuple_payload)
    assert create_tuple.status_code == 201
    tuple_id = create_tuple.json()["conditional_tuple_id"]

    cond_payload = {
        "conditional_and": True,
        "conditional_or": False,
        "conditional_tuple_ids": [tuple_id],
    }
    create_cond = requests.post(
        f"{BASE_URL}/object_fields/{field_id}/conditional_fields",
        json=cond_payload,
    )
    assert create_cond.status_code == 201
    cond_id = create_cond.json()["conditional_field_id"]

    list_cond = requests.get(f"{BASE_URL}/object_fields/{field_id}/conditional_fields")
    assert list_cond.status_code == 200
    assert list_cond.json()["num_conditional_fields"] == 1
    assert list_cond.json()["conditional_fields"][0]["conditional_field_id"] == cond_id
    assert tuple_id in list_cond.json()["conditional_fields"][0]["conditional_tuple_ids"]

    list_tuples = requests.get(f"{BASE_URL}/conditional_fields/{cond_id}/conditional_tuples")
    assert list_tuples.status_code == 200
    assert list_tuples.json()["num_conditional_tuples"] == 1

    tuple2_payload = {
        "indicator": "other",
        "operator": ">",
        "value": 2,
    }
    create_tuple2 = requests.post(
        f"{BASE_URL}/conditional_fields/{cond_id}/conditional_tuples",
        json=tuple2_payload,
    )
    assert create_tuple2.status_code == 201
    tuple2_id = create_tuple2.json()["conditional_tuple_id"]

    list_tuples_after = requests.get(f"{BASE_URL}/conditional_fields/{cond_id}/conditional_tuples")
    assert list_tuples_after.status_code == 200
    assert list_tuples_after.json()["num_conditional_tuples"] == 2

    disassociate_tuple2 = requests.delete(
        f"{BASE_URL}/conditional_fields/{cond_id}/conditional_tuples",
        json={"conditional_tuple_id": tuple2_id},
    )
    assert disassociate_tuple2.status_code == 204

    list_tuples_final = requests.get(f"{BASE_URL}/conditional_fields/{cond_id}/conditional_tuples")
    assert list_tuples_final.status_code == 200
    assert list_tuples_final.json()["num_conditional_tuples"] == 1

    delete_tuple = requests.delete(f"{BASE_URL}/conditional_tuples/{tuple_id}")
    assert delete_tuple.status_code == 200
    assert delete_tuple.json()["impacted_conditional_field_ids"] == [cond_id]

    delete_cond = requests.delete(f"{BASE_URL}/conditional_fields/{cond_id}")
    assert delete_cond.status_code == 200
    assert delete_cond.json()["impacted_object_field_ids"] == [field_id]

    requests.delete(f"{BASE_URL}/conditional_tuples/{tuple2_id}")
    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_global_conditional_routes_reject_parent_side_tracking_fields():
    tuple_payload = {
        "indicator": "flag",
        "operator": "==",
        "value": 1,
    }
    create_tuple = requests.post(f"{BASE_URL}/conditional_tuples", json=tuple_payload)
    assert create_tuple.status_code == 201
    tuple_id = create_tuple.json()["conditional_tuple_id"]

    rejected_conditional = requests.post(
        f"{BASE_URL}/conditional_fields",
        json={
            "conditional_and": True,
            "conditional_or": False,
            "conditional_tuple_ids": [tuple_id],
            "object_field_id": 1,
        },
    )
    assert rejected_conditional.status_code == 400

    create_conditional = requests.post(
        f"{BASE_URL}/conditional_fields",
        json={
            "conditional_and": True,
            "conditional_or": False,
            "conditional_tuple_ids": [tuple_id],
        },
    )
    assert create_conditional.status_code == 201
    conditional_id = create_conditional.json()["conditional_field_id"]

    rejected_tuple = requests.post(
        f"{BASE_URL}/conditional_tuples",
        json={
            "indicator": "other",
            "operator": ">",
            "value": 2,
            "conditional_field_id": conditional_id,
        },
    )
    assert rejected_tuple.status_code == 400

    rejected_until = requests.post(
        f"{BASE_URL}/until_conditionals",
        json={
            "condition_type": "size",
            "indicator": "length",
            "object_field_id": 1,
        },
    )
    assert rejected_until.status_code == 400

    create_until = requests.post(
        f"{BASE_URL}/until_conditionals",
        json={
            "condition_type": "size",
            "indicator": "length",
        },
    )
    assert create_until.status_code == 201
    until_id = create_until.json()["until_conditional_id"]

    requests.delete(f"{BASE_URL}/conditional_fields/{conditional_id}")
    requests.delete(f"{BASE_URL}/conditional_tuples/{tuple_id}")
    requests.delete(f"{BASE_URL}/until_conditionals/{until_id}")
