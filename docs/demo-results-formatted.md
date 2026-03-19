# Full Demo Results (Markdown)

This report is generated from all demo endpoint tests with structured request/response markdown formatting.

## Run Information

- Base URL: `http://localhost:5000`
- Started At: `2026-03-19T17:32:25.163174+00:00`
- Finished At: `2026-03-19T17:32:26.962407+00:00`
- Total Endpoints: `34`
- Passed: `34`
- Failed: `0`
- Total HTTP Exchanges: `294`
- Total Duration: `1782 ms`

## Endpoint Results

### 1. `bitfield_fields_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `139 ms`
- HTTP Exchanges: `13`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/scopes`
- URL: `http://localhost:5000/scopes`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `61 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_scopes": 0,
  "scopes": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/scopes`
- URL: `http://localhost:5000/scopes`
- Expected Status: `201`

Request Body:

```json
{
  "name": "general"
}
```

##### Response
- Status Code: `201`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "scope_id": 1
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/bitfields`
- URL: `http://localhost:5000/bitfields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_name": "Bitfield_20260319_173225_a2329239",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `9 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_id": 1
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/bitfields/1/bitfield_fields`
- URL: `http://localhost:5000/bitfields/1/bitfield_fields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_fields": [],
  "num_bitfield_fields": 0
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/bitfield_fields`
- URL: `http://localhost:5000/bitfield_fields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_field_ending_bit": 0,
  "bitfield_field_name": "BitfieldField_20260319_173225_770d9905",
  "bitfield_field_starting_bit": 0,
  "bitfield_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_field_id": 1
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/bitfields/1/bitfield_fields`
- URL: `http://localhost:5000/bitfields/1/bitfield_fields`
- Expected Status: `204`

Request Body:

```json
{
  "bitfield_field_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `8 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `GET`
- Path: `/bitfields/1/bitfield_fields`
- URL: `http://localhost:5000/bitfields/1/bitfield_fields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_fields": [
    {
      "bitfield_field_description": null,
      "bitfield_field_ending_bit": 0,
      "bitfield_field_id": 1,
      "bitfield_field_name": "BitfieldField_20260319_173225_770d9905",
      "bitfield_field_note": null,
      "bitfield_field_reference_type": null,
      "bitfield_field_starting_bit": 0,
      "bitfield_field_type": "uint"
    }
  ],
  "num_bitfield_fields": 1
}
```

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/bitfields/1/bitfield_fields`
- URL: `http://localhost:5000/bitfields/1/bitfield_fields`
- Expected Status: `204`

Request Body:

```json
{
  "bitfield_field_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 9

##### Request
- Method: `POST`
- Path: `/bitfields/1/bitfield_fields`
- URL: `http://localhost:5000/bitfields/1/bitfield_fields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_field_ending_bit": 0,
  "bitfield_field_name": "BitfieldField_20260319_173225_69d54093",
  "bitfield_field_starting_bit": 0,
  "bitfield_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_field_id": 2
}
```

#### Exchange 10

##### Request
- Method: `GET`
- Path: `/bitfield_fields/2`
- URL: `http://localhost:5000/bitfield_fields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_field_description": null,
  "bitfield_field_ending_bit": 0,
  "bitfield_field_id": 2,
  "bitfield_field_name": "BitfieldField_20260319_173225_69d54093",
  "bitfield_field_note": null,
  "bitfield_field_reference_type": null,
  "bitfield_field_starting_bit": 0,
  "bitfield_field_type": "uint"
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/bitfield_fields/2`
- URL: `http://localhost:5000/bitfield_fields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_bitfield_ids": [
    1
  ]
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/bitfield_fields/1`
- URL: `http://localhost:5000/bitfield_fields/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_bitfield_ids": []
}
```

#### Exchange 13

##### Request
- Method: `DELETE`
- Path: `/bitfields/1`
- URL: `http://localhost:5000/bitfields/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 2. `bitfields_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `24 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/bitfields`
- URL: `http://localhost:5000/bitfields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfields": [],
  "num_bitfields": 0
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/bitfields`
- URL: `http://localhost:5000/bitfields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_name": "Bitfield_20260319_173225_1d906d91",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_id": 2
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/bitfields/2`
- URL: `http://localhost:5000/bitfields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_field_ids": [],
  "bitfield_id": 2,
  "bitfield_name": "Bitfield_20260319_173225_1d906d91",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "scope_id": 1
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/bitfields/2`
- URL: `http://localhost:5000/bitfields/2`
- Expected Status: `204`

Request Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_name": "UpdatedBitfield",
  "bitfield_size": 32
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/bitfields/2`
- URL: `http://localhost:5000/bitfields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 3. `conditional_fields_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `91 ms`
- HTTP Exchanges: `13`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173225_1695d056",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 1
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/objects/1/object_fields`
- URL: `http://localhost:5000/objects/1/object_fields`
- Expected Status: `201`

Request Body:

```json
{
  "object_field_name": "Field_20260319_173225_9e801b41",
  "object_field_offset": 0,
  "object_field_size": 8,
  "object_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `9 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_field_id": 1
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/object_fields/1/conditional_fields`
- URL: `http://localhost:5000/object_fields/1/conditional_fields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_fields": [],
  "num_conditional_fields": 0
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/conditional_fields`
- URL: `http://localhost:5000/conditional_fields`
- Expected Status: `201`

Request Body:

```json
{
  "conditional_and": true,
  "conditional_or": false
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_field_id": 1
}
```

#### Exchange 5

##### Request
- Method: `PUT`
- Path: `/object_fields/1/conditional_fields`
- URL: `http://localhost:5000/object_fields/1/conditional_fields`
- Expected Status: `204`

Request Body:

```json
{
  "conditional_field_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `GET`
- Path: `/object_fields/1/conditional_fields`
- URL: `http://localhost:5000/object_fields/1/conditional_fields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_fields": [
    {
      "conditional_and": true,
      "conditional_field_id": 1,
      "conditional_or": false,
      "conditional_tuple_ids": []
    }
  ],
  "num_conditional_fields": 1
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/object_fields/1/conditional_fields`
- URL: `http://localhost:5000/object_fields/1/conditional_fields`
- Expected Status: `204`

Request Body:

```json
{
  "conditional_field_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `POST`
- Path: `/object_fields/1/conditional_fields`
- URL: `http://localhost:5000/object_fields/1/conditional_fields`
- Expected Status: `201`

Request Body:

```json
{
  "conditional_and": true,
  "conditional_or": false
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_field_id": 2
}
```

#### Exchange 9

##### Request
- Method: `GET`
- Path: `/conditional_fields/2`
- URL: `http://localhost:5000/conditional_fields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_and": true,
  "conditional_field_id": 2,
  "conditional_or": false,
  "conditional_tuple_ids": []
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/conditional_fields/2`
- URL: `http://localhost:5000/conditional_fields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": [
    1
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/conditional_fields/1`
- URL: `http://localhost:5000/conditional_fields/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": []
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/object_fields/1`
- URL: `http://localhost:5000/object_fields/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `9 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [
    1
  ]
}
```

#### Exchange 13

##### Request
- Method: `DELETE`
- Path: `/objects/1`
- URL: `http://localhost:5000/objects/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `11 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 4. `conditional_tuples_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `81 ms`
- HTTP Exchanges: `15`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173225_cfa8fe71",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 2
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/objects/2/object_fields`
- URL: `http://localhost:5000/objects/2/object_fields`
- Expected Status: `201`

Request Body:

```json
{
  "object_field_name": "Field_20260319_173225_f3c42e7f",
  "object_field_offset": 0,
  "object_field_size": 8,
  "object_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_field_id": 2
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/object_fields/2/conditional_fields`
- URL: `http://localhost:5000/object_fields/2/conditional_fields`
- Expected Status: `201`

Request Body:

```json
{
  "conditional_and": true,
  "conditional_or": false
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_field_id": 3
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/conditional_fields/3/conditional_tuples`
- URL: `http://localhost:5000/conditional_fields/3/conditional_tuples`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_tuples": [],
  "num_conditional_tuples": 0
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/conditional_tuples`
- URL: `http://localhost:5000/conditional_tuples`
- Expected Status: `201`

Request Body:

```json
{
  "indicator": "flag",
  "operator": "==",
  "value": 1
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_tuple_id": 1
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/conditional_fields/3/conditional_tuples`
- URL: `http://localhost:5000/conditional_fields/3/conditional_tuples`
- Expected Status: `204`

Request Body:

```json
{
  "conditional_tuple_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `GET`
- Path: `/conditional_fields/3/conditional_tuples`
- URL: `http://localhost:5000/conditional_fields/3/conditional_tuples`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_tuples": [
    {
      "conditional_tuple_id": 1,
      "indicator": "flag",
      "operator": "==",
      "value": 1
    }
  ],
  "num_conditional_tuples": 1
}
```

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/conditional_fields/3/conditional_tuples`
- URL: `http://localhost:5000/conditional_fields/3/conditional_tuples`
- Expected Status: `204`

Request Body:

```json
{
  "conditional_tuple_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 9

##### Request
- Method: `POST`
- Path: `/conditional_fields/3/conditional_tuples`
- URL: `http://localhost:5000/conditional_fields/3/conditional_tuples`
- Expected Status: `201`

Request Body:

```json
{
  "indicator": "flag",
  "operator": "==",
  "value": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_tuple_id": 2
}
```

#### Exchange 10

##### Request
- Method: `GET`
- Path: `/conditional_tuples/2`
- URL: `http://localhost:5000/conditional_tuples/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `2 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_tuple_id": 2,
  "indicator": "flag",
  "operator": "==",
  "value": 1
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/conditional_tuples/2`
- URL: `http://localhost:5000/conditional_tuples/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_conditional_field_ids": [
    3
  ]
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/conditional_tuples/1`
- URL: `http://localhost:5000/conditional_tuples/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_conditional_field_ids": []
}
```

#### Exchange 13

##### Request
- Method: `DELETE`
- Path: `/conditional_fields/3`
- URL: `http://localhost:5000/conditional_fields/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": [
    2
  ]
}
```

#### Exchange 14

##### Request
- Method: `DELETE`
- Path: `/object_fields/2`
- URL: `http://localhost:5000/object_fields/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [
    2
  ]
}
```

#### Exchange 15

##### Request
- Method: `DELETE`
- Path: `/objects/2`
- URL: `http://localhost:5000/objects/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 5. `configuration_copyright_entries`

- Status: **PASS**
- Exit Code: `0`
- Duration: `90 ms`
- HTTP Exchanges: `12`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173225_a494e288"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 1
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173225_a494e288/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_a494e288/configuration`
- Expected Status: `201`

Request Body:

```json
{
  "entry_point": "parse_demo",
  "long_description": "Demo configuration",
  "short_description": "Demo config",
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

##### Response
- Status Code: `201`
- Duration: `12 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 1
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/configurations/1/copyright_entries`
- URL: `http://localhost:5000/configurations/1/copyright_entries`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_entries": [],
  "num_copyright_entries": 0
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/configurations/1/copyright_entries`
- URL: `http://localhost:5000/configurations/1/copyright_entries`
- Expected Status: `201`

Request Body:

```json
{
  "copyright_contact_email": "config@example.com",
  "copyright_holder_name": "Config Holder",
  "license": "MIT"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_id": 1
}
```

#### Exchange 5

##### Request
- Method: `GET`
- Path: `/configurations/1/copyright_entries`
- URL: `http://localhost:5000/configurations/1/copyright_entries`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_entries": [
    {
      "copyright_contact_email": "config@example.com",
      "copyright_holder_name": "Config Holder",
      "copyright_id": 1,
      "license": "MIT"
    }
  ],
  "num_copyright_entries": 1
}
```

#### Exchange 6

##### Request
- Method: `POST`
- Path: `/copyright_entries`
- URL: `http://localhost:5000/copyright_entries`
- Expected Status: `201`

Request Body:

```json
{
  "copyright_contact_email": "demo@example.com",
  "copyright_holder_name": "Demo Holder",
  "license": "MIT"
}
```

##### Response
- Status Code: `201`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_id": 2
}
```

#### Exchange 7

##### Request
- Method: `PUT`
- Path: `/configurations/1/copyright_entries`
- URL: `http://localhost:5000/configurations/1/copyright_entries`
- Expected Status: `204`

Request Body:

```json
{
  "copyright_id": 2
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/configurations/1/copyright_entries`
- URL: `http://localhost:5000/configurations/1/copyright_entries`
- Expected Status: `204`

Request Body:

```json
{
  "copyright_id": 2
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/copyright_entries/1`
- URL: `http://localhost:5000/copyright_entries/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173225_a494e288"
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/copyright_entries/2`
- URL: `http://localhost:5000/copyright_entries/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_a494e288/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_a494e288/configuration`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `14 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_a494e288`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_a494e288`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `10 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 6. `configuration_port_tuples`

- Status: **PASS**
- Exit Code: `0`
- Duration: `75 ms`
- HTTP Exchanges: `12`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173225_b3e87795"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 2
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173225_b3e87795/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_b3e87795/configuration`
- Expected Status: `201`

Request Body:

```json
{
  "entry_point": "parse_demo",
  "long_description": "Demo configuration",
  "short_description": "Demo config",
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 2
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/configurations/2/port_tuples`
- URL: `http://localhost:5000/configurations/2/port_tuples`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_port_tuples": 0,
  "port_tuples": []
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/configurations/2/port_tuples`
- URL: `http://localhost:5000/configurations/2/port_tuples`
- Expected Status: `201`

Request Body:

```json
{
  "number": 80,
  "tcp_or_udp": "tcp"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "port_tuple_id": 1
}
```

#### Exchange 5

##### Request
- Method: `GET`
- Path: `/configurations/2/port_tuples`
- URL: `http://localhost:5000/configurations/2/port_tuples`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_port_tuples": 1,
  "port_tuples": [
    {
      "number": 80,
      "port_tuple_id": 1,
      "tcp_or_udp": "tcp"
    }
  ]
}
```

#### Exchange 6

##### Request
- Method: `POST`
- Path: `/port_tuples`
- URL: `http://localhost:5000/port_tuples`
- Expected Status: `201`

Request Body:

```json
{
  "number": 443,
  "tcp_or_udp": "tcp"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "port_tuple_id": 2
}
```

#### Exchange 7

##### Request
- Method: `PUT`
- Path: `/configurations/2/port_tuples`
- URL: `http://localhost:5000/configurations/2/port_tuples`
- Expected Status: `204`

Request Body:

```json
{
  "port_tuple_id": 2
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/configurations/2/port_tuples`
- URL: `http://localhost:5000/configurations/2/port_tuples`
- Expected Status: `204`

Request Body:

```json
{
  "port_tuple_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/port_tuples/1`
- URL: `http://localhost:5000/port_tuples/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/port_tuples/2`
- URL: `http://localhost:5000/port_tuples/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173225_b3e87795"
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_b3e87795/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_b3e87795/configuration`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `10 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_b3e87795`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_b3e87795`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 7. `configuration_scope`

- Status: **PASS**
- Exit Code: `0`
- Duration: `73 ms`
- HTTP Exchanges: `12`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173225_7a0def4b"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 3
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173225_7a0def4b/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_7a0def4b/configuration`
- Expected Status: `201`

Request Body:

```json
{
  "entry_point": "parse_demo",
  "long_description": "Demo configuration",
  "short_description": "Demo config",
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

##### Response
- Status Code: `201`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 3
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/configurations/3/scopes`
- URL: `http://localhost:5000/configurations/3/scopes`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_scopes": 1,
  "scopes": [
    {
      "name": "general",
      "scope_id": 4
    }
  ]
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/configurations/3/scopes`
- URL: `http://localhost:5000/configurations/3/scopes`
- Expected Status: `201`

Request Body:

```json
{
  "name": "ConfigScope_20260319_173225_c06be608"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "scope_id": 5
}
```

#### Exchange 5

##### Request
- Method: `GET`
- Path: `/configurations/3/scopes`
- URL: `http://localhost:5000/configurations/3/scopes`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_scopes": 2,
  "scopes": [
    {
      "name": "general",
      "scope_id": 4
    },
    {
      "name": "ConfigScope_20260319_173225_c06be608",
      "scope_id": 5
    }
  ]
}
```

#### Exchange 6

##### Request
- Method: `POST`
- Path: `/scopes`
- URL: `http://localhost:5000/scopes`
- Expected Status: `201`

Request Body:

```json
{
  "name": "Scope_20260319_173225_695fd5c4"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "scope_id": 6
}
```

#### Exchange 7

##### Request
- Method: `PUT`
- Path: `/configurations/3/scopes`
- URL: `http://localhost:5000/configurations/3/scopes`
- Expected Status: `204`

Request Body:

```json
{
  "scope_id": 6
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/configurations/3/scopes`
- URL: `http://localhost:5000/configurations/3/scopes`
- Expected Status: `204`

Request Body:

```json
{
  "scope_id": 5
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/scopes/5`
- URL: `http://localhost:5000/scopes/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/scopes/6`
- URL: `http://localhost:5000/scopes/6`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173225_7a0def4b"
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_7a0def4b/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_7a0def4b/configuration`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `9 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_7a0def4b`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_7a0def4b`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 8. `configuration_user_types`

- Status: **PASS**
- Exit Code: `0`
- Duration: `73 ms`
- HTTP Exchanges: `12`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173225_c005bfe8"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 4
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173225_c005bfe8/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_c005bfe8/configuration`
- Expected Status: `201`

Request Body:

```json
{
  "entry_point": "parse_demo",
  "long_description": "Demo configuration",
  "short_description": "Demo config",
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

##### Response
- Status Code: `201`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 4
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/configurations/4/user_types`
- URL: `http://localhost:5000/configurations/4/user_types`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_user_types": 0,
  "user_types": []
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/configurations/4/user_types`
- URL: `http://localhost:5000/configurations/4/user_types`
- Expected Status: `201`

Request Body:

```json
{
  "function_name": "fn",
  "return_type": "uint",
  "type_name": "ConfigUserType_20260319_173225_928e94fb"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "user_type_id": 1
}
```

#### Exchange 5

##### Request
- Method: `GET`
- Path: `/configurations/4/user_types`
- URL: `http://localhost:5000/configurations/4/user_types`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_user_types": 1,
  "user_types": [
    {
      "function_name": "fn",
      "return_type": "uint",
      "type_name": "ConfigUserType_20260319_173225_928e94fb",
      "user_type_id": 1
    }
  ]
}
```

#### Exchange 6

##### Request
- Method: `POST`
- Path: `/user_types`
- URL: `http://localhost:5000/user_types`
- Expected Status: `201`

Request Body:

```json
{
  "function_name": "fn",
  "return_type": "uint",
  "type_name": "UserType_20260319_173225_cd84c766"
}
```

##### Response
- Status Code: `201`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "user_type_id": 2
}
```

#### Exchange 7

##### Request
- Method: `PUT`
- Path: `/configurations/4/user_types`
- URL: `http://localhost:5000/configurations/4/user_types`
- Expected Status: `204`

Request Body:

```json
{
  "user_type_id": 2
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/configurations/4/user_types`
- URL: `http://localhost:5000/configurations/4/user_types`
- Expected Status: `204`

Request Body:

```json
{
  "user_type_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/user_types/1`
- URL: `http://localhost:5000/user_types/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/user_types/2`
- URL: `http://localhost:5000/user_types/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173225_c005bfe8"
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_c005bfe8/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_c005bfe8/configuration`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `9 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173225_c005bfe8`
- URL: `http://localhost:5000/parsers/Parser_20260319_173225_c005bfe8`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 9. `copyright_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `22 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/copyright_entries`
- URL: `http://localhost:5000/copyright_entries`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_entries": [],
  "num_copyright_entries": 0
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/copyright_entries`
- URL: `http://localhost:5000/copyright_entries`
- Expected Status: `201`

Request Body:

```json
{
  "copyright_contact_email": "demo@example.com",
  "copyright_holder_name": "Demo Holder",
  "license": "MIT"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_id": 3
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/copyright_entries/3`
- URL: `http://localhost:5000/copyright_entries/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "copyright_contact_email": "demo@example.com",
  "copyright_holder_name": "Demo Holder",
  "copyright_id": 3,
  "license": "MIT"
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/copyright_entries/3`
- URL: `http://localhost:5000/copyright_entries/3`
- Expected Status: `204`

Request Body:

```json
{
  "copyright_contact_email": "updated@example.com",
  "copyright_holder_name": "Updated Holder",
  "license": "Apache-2.0"
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/copyright_entries/3`
- URL: `http://localhost:5000/copyright_entries/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 10. `dependencies_object`

- Status: **PASS**
- Exit Code: `0`
- Duration: `40 ms`
- HTTP Exchanges: `7`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173225_6bcea01e",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 3
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/dependencies`
- URL: `http://localhost:5000/dependencies`
- Expected Status: `201`

Request Body:

```json
{
  "description": "Demo dependency",
  "endianness": "little",
  "name": "Dependency_20260319_173225_1a16c57a",
  "notes": "Demo notes",
  "reference_type": "uint",
  "scope": "general",
  "size": 8,
  "type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependency_id": 1
}
```

#### Exchange 3

##### Request
- Method: `PUT`
- Path: `/objects/3/dependencies`
- URL: `http://localhost:5000/objects/3/dependencies`
- Expected Status: `204`

Request Body:

```json
{
  "dependency_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/objects/3/dependencies`
- URL: `http://localhost:5000/objects/3/dependencies`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependencies": [
    {
      "dependency_id": 1,
      "description": "Demo dependency",
      "endianness": "little",
      "name": "Dependency_20260319_173225_1a16c57a",
      "notes": "Demo notes",
      "reference_type": "uint",
      "scope": "general",
      "size": 8,
      "type": "uint"
    }
  ],
  "num_dependencies": 1
}
```

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/objects/3/dependencies`
- URL: `http://localhost:5000/objects/3/dependencies`
- Expected Status: `204`

Request Body:

```json
{
  "dependency_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `DELETE`
- Path: `/dependencies/1`
- URL: `http://localhost:5000/dependencies/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [],
  "impacted_switch_ids": []
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/objects/3`
- URL: `http://localhost:5000/objects/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 11. `dependencies_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `21 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/dependencies`
- URL: `http://localhost:5000/dependencies`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependencies": [],
  "num_dependencies": 0
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/dependencies`
- URL: `http://localhost:5000/dependencies`
- Expected Status: `201`

Request Body:

```json
{
  "description": "Demo dependency",
  "endianness": "little",
  "name": "Dependency_20260319_173225_3921ace2",
  "notes": "Demo notes",
  "reference_type": "uint",
  "scope": "general",
  "size": 8,
  "type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependency_id": 2
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/dependencies/2`
- URL: `http://localhost:5000/dependencies/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependency_id": 2,
  "description": "Demo dependency",
  "endianness": "little",
  "name": "Dependency_20260319_173225_3921ace2",
  "notes": "Demo notes",
  "reference_type": "uint",
  "scope": "general",
  "size": 8,
  "type": "uint"
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/dependencies/2`
- URL: `http://localhost:5000/dependencies/2`
- Expected Status: `204`

Request Body:

```json
{
  "endianness": "little",
  "name": "UpdatedDependency",
  "reference_type": "uint",
  "scope": "general",
  "size": 8,
  "type": "uint"
}
```

##### Response
- Status Code: `204`
- Duration: `4 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/dependencies/2`
- URL: `http://localhost:5000/dependencies/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [],
  "impacted_switch_ids": []
}
```

### 12. `dependencies_switch`

- Status: **PASS**
- Exit Code: `0`
- Duration: `43 ms`
- HTTP Exchanges: `7`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/switches`
- URL: `http://localhost:5000/switches`
- Expected Status: `201`

Request Body:

```json
{
  "scope_id": 1,
  "switch_name": "Switch_20260319_173225_70bc4551",
  "switch_option_ids": []
}
```

##### Response
- Status Code: `201`
- Duration: `9 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_id": 1
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/dependencies`
- URL: `http://localhost:5000/dependencies`
- Expected Status: `201`

Request Body:

```json
{
  "description": "Demo dependency",
  "endianness": "little",
  "name": "Dependency_20260319_173225_73437e90",
  "notes": "Demo notes",
  "reference_type": "uint",
  "scope": "general",
  "size": 8,
  "type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependency_id": 3
}
```

#### Exchange 3

##### Request
- Method: `PUT`
- Path: `/switches/1/dependencies`
- URL: `http://localhost:5000/switches/1/dependencies`
- Expected Status: `204`

Request Body:

```json
{
  "dependency_id": 3
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/switches/1/dependencies`
- URL: `http://localhost:5000/switches/1/dependencies`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "dependencies": [
    {
      "dependency_id": 3,
      "description": "Demo dependency",
      "endianness": "little",
      "name": "Dependency_20260319_173225_73437e90",
      "notes": "Demo notes",
      "reference_type": "uint",
      "scope": "general",
      "size": 8,
      "type": "uint"
    }
  ],
  "num_dependencies": 1
}
```

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/switches/1/dependencies`
- URL: `http://localhost:5000/switches/1/dependencies`
- Expected Status: `204`

Request Body:

```json
{
  "dependency_id": 3
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `DELETE`
- Path: `/dependencies/3`
- URL: `http://localhost:5000/dependencies/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [],
  "impacted_switch_ids": []
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/switches/1`
- URL: `http://localhost:5000/switches/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 13. `enum_values_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `26 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/enum_values`
- URL: `http://localhost:5000/enum_values`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_values": [],
  "num_enum_values": 0
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/enum_values`
- URL: `http://localhost:5000/enum_values`
- Expected Status: `201`

Request Body:

```json
{
  "enum_log_value": "ENUM_ONE",
  "enum_value": "1",
  "enum_value_name": "EnumValue_20260319_173225_4c7fa968",
  "enum_value_note": "Demo enum value"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_value_id": 1
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/enum_values/1`
- URL: `http://localhost:5000/enum_values/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_log_value": "ENUM_ONE",
  "enum_value": "1",
  "enum_value_id": 1,
  "enum_value_name": "EnumValue_20260319_173225_4c7fa968",
  "enum_value_note": "Demo enum value"
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/enum_values/1`
- URL: `http://localhost:5000/enum_values/1`
- Expected Status: `204`

Request Body:

```json
{
  "enum_log_value": "ENUM_TWO",
  "enum_value": "2",
  "enum_value_name": "UpdatedValue"
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/enum_values/1`
- URL: `http://localhost:5000/enum_values/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_enum_ids": []
}
```

### 14. `enums_enum_values`

- Status: **PASS**
- Exit Code: `0`
- Duration: `60 ms`
- HTTP Exchanges: `10`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "Enum_20260319_173225_560765f2",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 1
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/enums/1/enum_values`
- URL: `http://localhost:5000/enums/1/enum_values`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_values": [],
  "num_enum_values": 0
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/enums/1/enum_values`
- URL: `http://localhost:5000/enums/1/enum_values`
- Expected Status: `201`

Request Body:

```json
{
  "enum_log_value": "ENUM_ONE",
  "enum_value": "1",
  "enum_value_name": "EnumValue_20260319_173225_a1d6dcd4",
  "enum_value_note": "Demo enum value"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_value_id": 2
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/enums/1/enum_values`
- URL: `http://localhost:5000/enums/1/enum_values`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_values": [
    {
      "enum_log_value": "ENUM_ONE",
      "enum_value": "1",
      "enum_value_id": 2,
      "enum_value_name": "EnumValue_20260319_173225_a1d6dcd4",
      "enum_value_note": "Demo enum value"
    }
  ],
  "num_enum_values": 1
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/enum_values`
- URL: `http://localhost:5000/enum_values`
- Expected Status: `201`

Request Body:

```json
{
  "enum_log_value": "ENUM_ONE",
  "enum_value": "1",
  "enum_value_name": "EnumValue_20260319_173225_3acc3d80",
  "enum_value_note": "Demo enum value"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_value_id": 3
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/enums/1/enum_values`
- URL: `http://localhost:5000/enums/1/enum_values`
- Expected Status: `204`

Request Body:

```json
{
  "enum_value_id": 3
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/enums/1/enum_values`
- URL: `http://localhost:5000/enums/1/enum_values`
- Expected Status: `204`

Request Body:

```json
{
  "enum_value_id": 2
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/enum_values/2`
- URL: `http://localhost:5000/enum_values/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_enum_ids": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/enum_values/3`
- URL: `http://localhost:5000/enum_values/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_enum_ids": [
    1
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/enums/1`
- URL: `http://localhost:5000/enums/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 15. `enums_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `78 ms`
- HTTP Exchanges: `15`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enums": [],
  "num_enums": 0
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "Enum_20260319_173226_b1e06c7c",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 2
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/enums/2`
- URL: `http://localhost:5000/enums/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_endianness": "little",
  "enum_id": 2,
  "enum_name": "Enum_20260319_173226_b1e06c7c",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "enum_value_ids": [],
  "scope_id": 1
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/enums/2`
- URL: `http://localhost:5000/enums/2`
- Expected Status: `204`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "UpdatedEnum",
  "enum_size": 8
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/enums/2`
- URL: `http://localhost:5000/enums/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 6

##### Request
- Method: `POST`
- Path: `/enum_values`
- URL: `http://localhost:5000/enum_values`
- Expected Status: `201`

Request Body:

```json
{
  "enum_log_value": "ENUM_ONE",
  "enum_value": "1",
  "enum_value_name": "EnumValue_20260319_173226_4a5dfbb9",
  "enum_value_note": "Demo enum value"
}
```

##### Response
- Status Code: `201`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_value_id": 4
}
```

#### Exchange 7

##### Request
- Method: `POST`
- Path: `/enum_values`
- URL: `http://localhost:5000/enum_values`
- Expected Status: `201`

Request Body:

```json
{
  "enum_log_value": "ENUM_ONE",
  "enum_value": "1",
  "enum_value_name": "EnumValue_20260319_173226_ba4fa2f3",
  "enum_value_note": "Demo enum value"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_value_id": 5
}
```

#### Exchange 8

##### Request
- Method: `POST`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "Enum_20260319_173226_4285af85",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "enum_value_ids": [
    4,
    5
  ]
}
```

##### Response
- Status Code: `201`
- Duration: `10 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 3
}
```

#### Exchange 9

##### Request
- Method: `GET`
- Path: `/enums/3`
- URL: `http://localhost:5000/enums/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_endianness": "little",
  "enum_id": 3,
  "enum_name": "Enum_20260319_173226_4285af85",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "enum_value_ids": [
    4,
    5
  ],
  "scope_id": 1
}
```

#### Exchange 10

##### Request
- Method: `POST`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_name": "Enum_20260319_173226_7fcfcb69",
  "enum_size": 8
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 4
}
```

#### Exchange 11

##### Request
- Method: `GET`
- Path: `/enums/4`
- URL: `http://localhost:5000/enums/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_endianness": null,
  "enum_id": 4,
  "enum_name": "Enum_20260319_173226_7fcfcb69",
  "enum_notes": null,
  "enum_reference": null,
  "enum_size": 8,
  "enum_value_ids": [],
  "scope_id": 1
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/enum_values/4`
- URL: `http://localhost:5000/enum_values/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_enum_ids": [
    3
  ]
}
```

#### Exchange 13

##### Request
- Method: `DELETE`
- Path: `/enum_values/5`
- URL: `http://localhost:5000/enum_values/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_enum_ids": [
    3
  ]
}
```

#### Exchange 14

##### Request
- Method: `DELETE`
- Path: `/enums/3`
- URL: `http://localhost:5000/enums/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 15

##### Request
- Method: `DELETE`
- Path: `/enums/4`
- URL: `http://localhost:5000/enums/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 16. `inputs_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `71 ms`
- HTTP Exchanges: `13`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_576a75c7",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 4
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/objects/4/object_fields`
- URL: `http://localhost:5000/objects/4/object_fields`
- Expected Status: `201`

Request Body:

```json
{
  "object_field_name": "Field_20260319_173226_492d1d38",
  "object_field_offset": 0,
  "object_field_size": 8,
  "object_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_field_id": 3
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/object_fields/3/inputs`
- URL: `http://localhost:5000/object_fields/3/inputs`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "inputs": [],
  "num_inputs": 0
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/inputs`
- URL: `http://localhost:5000/inputs`
- Expected Status: `201`

Request Body:

```json
{
  "is_additional": false,
  "source": "field"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "input_id": 1
}
```

#### Exchange 5

##### Request
- Method: `PUT`
- Path: `/object_fields/3/inputs`
- URL: `http://localhost:5000/object_fields/3/inputs`
- Expected Status: `204`

Request Body:

```json
{
  "input_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `GET`
- Path: `/object_fields/3/inputs`
- URL: `http://localhost:5000/object_fields/3/inputs`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "inputs": [
    {
      "input_id": 1,
      "is_additional": false,
      "source": "field"
    }
  ],
  "num_inputs": 1
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/object_fields/3/inputs`
- URL: `http://localhost:5000/object_fields/3/inputs`
- Expected Status: `204`

Request Body:

```json
{
  "input_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `POST`
- Path: `/object_fields/3/inputs`
- URL: `http://localhost:5000/object_fields/3/inputs`
- Expected Status: `201`

Request Body:

```json
{
  "is_additional": false,
  "source": "field"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "input_id": 2
}
```

#### Exchange 9

##### Request
- Method: `GET`
- Path: `/inputs/2`
- URL: `http://localhost:5000/inputs/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "input_id": 2,
  "is_additional": false,
  "source": "field"
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/inputs/2`
- URL: `http://localhost:5000/inputs/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": [
    3
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/inputs/1`
- URL: `http://localhost:5000/inputs/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": []
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/object_fields/3`
- URL: `http://localhost:5000/object_fields/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [
    4
  ]
}
```

#### Exchange 13

##### Request
- Method: `DELETE`
- Path: `/objects/4`
- URL: `http://localhost:5000/objects/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 17. `object_fields_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `68 ms`
- HTTP Exchanges: `11`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_92223893",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 5
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/objects/5/object_fields`
- URL: `http://localhost:5000/objects/5/object_fields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_object_fields": 0,
  "object_fields": []
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/object_fields`
- URL: `http://localhost:5000/object_fields`
- Expected Status: `201`

Request Body:

```json
{
  "object_field_name": "Field_20260319_173226_cf316799",
  "object_field_offset": 0,
  "object_field_size": 8,
  "object_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_field_id": 4
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/objects/5/object_fields`
- URL: `http://localhost:5000/objects/5/object_fields`
- Expected Status: `204`

Request Body:

```json
{
  "object_field_id": 4
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `GET`
- Path: `/objects/5/object_fields`
- URL: `http://localhost:5000/objects/5/object_fields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_object_fields": 1,
  "object_fields": [
    {
      "conditional_field_ids": [],
      "input_ids": [],
      "object_field_description": null,
      "object_field_element_type": null,
      "object_field_endianness": null,
      "object_field_id": 4,
      "object_field_name": "Field_20260319_173226_cf316799",
      "object_field_notes": null,
      "object_field_offset": 0,
      "object_field_reference_scope": null,
      "object_field_reference_type": null,
      "object_field_size": 8,
      "object_field_type": "uint",
      "until_conditional_ids": []
    }
  ]
}
```

#### Exchange 6

##### Request
- Method: `DELETE`
- Path: `/objects/5/object_fields`
- URL: `http://localhost:5000/objects/5/object_fields`
- Expected Status: `204`

Request Body:

```json
{
  "object_field_id": 4
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `POST`
- Path: `/objects/5/object_fields`
- URL: `http://localhost:5000/objects/5/object_fields`
- Expected Status: `201`

Request Body:

```json
{
  "object_field_name": "Field_20260319_173226_a5978186",
  "object_field_offset": 0,
  "object_field_size": 8,
  "object_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_field_id": 5
}
```

#### Exchange 8

##### Request
- Method: `GET`
- Path: `/object_fields/5`
- URL: `http://localhost:5000/object_fields/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "conditional_field_ids": [],
  "dependency_ids": [],
  "input_ids": [],
  "object_field_description": null,
  "object_field_element_type": null,
  "object_field_endianness": null,
  "object_field_id": 5,
  "object_field_name": "Field_20260319_173226_a5978186",
  "object_field_notes": null,
  "object_field_offset": 0,
  "object_field_reference_scope": null,
  "object_field_reference_type": null,
  "object_field_size": 8,
  "object_field_type": "uint",
  "until_conditional_ids": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/object_fields/5`
- URL: `http://localhost:5000/object_fields/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [
    5
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/object_fields/4`
- URL: `http://localhost:5000/object_fields/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": []
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/objects/5`
- URL: `http://localhost:5000/objects/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 18. `objects_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `24 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_objects": 0,
  "objects": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_04671144",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 6
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/objects/6`
- URL: `http://localhost:5000/objects/6`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_field_ids": [],
  "object_id": 6,
  "object_name": "Object_20260319_173226_04671144",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/objects/6`
- URL: `http://localhost:5000/objects/6`
- Expected Status: `204`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "UpdatedObject"
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/objects/6`
- URL: `http://localhost:5000/objects/6`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 19. `parsers_bitfields`

- Status: **PASS**
- Exit Code: `0`
- Duration: `58 ms`
- HTTP Exchanges: `10`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_9c205763"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 5
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_9c205763/bitfields`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_9c205763/bitfields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfields": [],
  "num_bitfields": 0
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173226_9c205763/bitfields`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_9c205763/bitfields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_name": "Bitfield_20260319_173226_e5c7b788",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_id": 3
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_9c205763/bitfields`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_9c205763/bitfields`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfields": [
    {
      "bitfield_endianness": "little",
      "bitfield_field_ids": [],
      "bitfield_id": 3,
      "bitfield_name": "Bitfield_20260319_173226_e5c7b788",
      "bitfield_note": "Demo note",
      "bitfield_reference": "Demo bitfield",
      "bitfield_size": 32,
      "scope_id": 1
    }
  ],
  "num_bitfields": 1
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/bitfields`
- URL: `http://localhost:5000/bitfields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_name": "Bitfield_20260319_173226_12bb0963",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_id": 4
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/parsers/Parser_20260319_173226_9c205763/bitfields`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_9c205763/bitfields`
- Expected Status: `204`

Request Body:

```json
{
  "bitfield_id": 4
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_9c205763/bitfields`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_9c205763/bitfields`
- Expected Status: `204`

Request Body:

```json
{
  "bitfield_id": 3
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/bitfields/3`
- URL: `http://localhost:5000/bitfields/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/bitfields/4`
- URL: `http://localhost:5000/bitfields/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_9c205763"
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_9c205763`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_9c205763`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 20. `parsers_configuration`

- Status: **PASS**
- Exit Code: `0`
- Duration: `55 ms`
- HTTP Exchanges: `8`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_df15d844"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 6
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_df15d844/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844/configuration`
- Expected Status: `404`

Request Body:

_No body_

##### Response
- Status Code: `404`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "error": "Parser has no configuration"
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173226_df15d844/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844/configuration`
- Expected Status: `201`

Request Body:

```json
{
  "entry_point": "parse_demo",
  "long_description": "Demo configuration",
  "short_description": "Demo config",
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

##### Response
- Status Code: `201`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 5
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_df15d844/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844/configuration`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 5,
  "conversion_file": null,
  "copyright_id": null,
  "entry_point": "parse_demo",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "long_description": "Demo configuration",
  "port_tuple_ids": [],
  "short_description": "Demo config",
  "signature_file": null,
  "user_type_ids": [],
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

#### Exchange 5

##### Request
- Method: `PUT`
- Path: `/parsers/Parser_20260319_173226_df15d844/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844/configuration`
- Expected Status: `200`

Request Body:

```json
{
  "entry_point": "parse_demo_updated",
  "long_description": "Updated configuration",
  "short_description": "Updated",
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false
}
```

##### Response
- Status Code: `200`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 5
}
```

#### Exchange 6

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_df15d844/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844/configuration`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "configuration_id": 5,
  "conversion_file": null,
  "copyright_id": null,
  "entry_point": "parse_demo_updated",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "long_description": "Updated configuration",
  "port_tuple_ids": [],
  "short_description": "Updated",
  "signature_file": null,
  "user_type_ids": [],
  "uses_layer_2": false,
  "uses_tcp": true,
  "uses_udp": false,
  "version": "1.0.0"
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_df15d844/configuration`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844/configuration`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `9 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_df15d844`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_df15d844`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 21. `parsers_enums`

- Status: **PASS**
- Exit Code: `0`
- Duration: `57 ms`
- HTTP Exchanges: `10`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_8e1b0c04"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 7
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_8e1b0c04/enums`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_8e1b0c04/enums`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enums": [],
  "num_enums": 0
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173226_8e1b0c04/enums`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_8e1b0c04/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "Enum_20260319_173226_08ff605c",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 5
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_8e1b0c04/enums`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_8e1b0c04/enums`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 5,
      "enum_name": "Enum_20260319_173226_08ff605c",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "enum_value_ids": [],
      "scope_id": 1
    }
  ],
  "num_enums": 1
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "Enum_20260319_173226_7c7be4ff",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 6
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/parsers/Parser_20260319_173226_8e1b0c04/enums`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_8e1b0c04/enums`
- Expected Status: `204`

Request Body:

```json
{
  "enum_id": 6
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_8e1b0c04/enums`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_8e1b0c04/enums`
- Expected Status: `204`

Request Body:

```json
{
  "enum_id": 5
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/enums/5`
- URL: `http://localhost:5000/enums/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/enums/6`
- URL: `http://localhost:5000/enums/6`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_8e1b0c04"
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_8e1b0c04`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_8e1b0c04`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 22. `parsers_item`

- Status: **PASS**
- Exit Code: `0`
- Duration: `90 ms`
- HTTP Exchanges: `12`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_c4c051a8"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 8
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/enums`
- URL: `http://localhost:5000/enums`
- Expected Status: `201`

Request Body:

```json
{
  "enum_endianness": "little",
  "enum_name": "Enum_20260319_173226_e13472e4",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "enum_id": 7
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/bitfields`
- URL: `http://localhost:5000/bitfields`
- Expected Status: `201`

Request Body:

```json
{
  "bitfield_endianness": "little",
  "bitfield_name": "Bitfield_20260319_173226_d2dc7cdf",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_id": 5
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_aaae708e",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 7
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/switches`
- URL: `http://localhost:5000/switches`
- Expected Status: `201`

Request Body:

```json
{
  "scope_id": 1,
  "switch_name": "Switch_20260319_173226_fbea98bf",
  "switch_option_ids": []
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_id": 2
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/parsers/Parser_20260319_173226_c4c051a8`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_c4c051a8`
- Expected Status: `200`

Request Body:

```json
{
  "bitfield_ids": [
    5
  ],
  "enum_ids": [
    7
  ],
  "object_ids": [
    7
  ],
  "switch_ids": [
    2
  ]
}
```

##### Response
- Status Code: `200`
- Duration: `17 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 8
}
```

#### Exchange 7

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_c4c051a8`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_c4c051a8`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_ids": [
    5
  ],
  "configuration_id": null,
  "enum_ids": [
    7
  ],
  "object_ids": [
    7
  ],
  "parser_id": 8,
  "parser_name": "Parser_20260319_173226_c4c051a8",
  "switch_ids": [
    2
  ]
}
```

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/enums/7`
- URL: `http://localhost:5000/enums/7`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_c4c051a8"
  ]
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/bitfields/5`
- URL: `http://localhost:5000/bitfields/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_c4c051a8"
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/objects/7`
- URL: `http://localhost:5000/objects/7`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_c4c051a8"
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/switches/2`
- URL: `http://localhost:5000/switches/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_c4c051a8"
  ]
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_c4c051a8`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_c4c051a8`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 23. `parsers_objects`

- Status: **PASS**
- Exit Code: `0`
- Duration: `58 ms`
- HTTP Exchanges: `10`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_7cb067ca"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 9
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_7cb067ca/objects`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_7cb067ca/objects`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_objects": 0,
  "objects": []
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173226_7cb067ca/objects`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_7cb067ca/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_dcbdda37",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 8
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_7cb067ca/objects`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_7cb067ca/objects`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_objects": 1,
  "objects": [
    {
      "log_independently": true,
      "log_with_parent": false,
      "object_field_ids": [],
      "object_id": 8,
      "object_name": "Object_20260319_173226_dcbdda37",
      "object_note": "Demo note",
      "object_reference": "Demo object",
      "scope_id": 1
    }
  ]
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_44186e2e",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 9
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/parsers/Parser_20260319_173226_7cb067ca/objects`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_7cb067ca/objects`
- Expected Status: `204`

Request Body:

```json
{
  "object_id": 9
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_7cb067ca/objects`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_7cb067ca/objects`
- Expected Status: `204`

Request Body:

```json
{
  "object_id": 8
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/objects/8`
- URL: `http://localhost:5000/objects/8`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/objects/9`
- URL: `http://localhost:5000/objects/9`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_7cb067ca"
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_7cb067ca`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_7cb067ca`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 24. `parsers_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `29 ms`
- HTTP Exchanges: `6`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_parsers": 0,
  "parsers": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_911d085b"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 10
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_911d085b`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_911d085b`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "bitfield_ids": [],
  "configuration_id": null,
  "enum_ids": [],
  "object_ids": [],
  "parser_id": 10,
  "parser_name": "Parser_20260319_173226_911d085b",
  "switch_ids": []
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_parsers": 1,
  "parsers": [
    {
      "bitfield_ids": [],
      "configuration_id": null,
      "enum_ids": [],
      "object_ids": [],
      "parser_id": 10,
      "parser_name": "Parser_20260319_173226_911d085b",
      "switch_ids": []
    }
  ]
}
```

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_911d085b`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_911d085b`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `GET`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `2 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_parsers": 0,
  "parsers": []
}
```

### 25. `parsers_switches`

- Status: **PASS**
- Exit Code: `0`
- Duration: `60 ms`
- HTTP Exchanges: `10`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/parsers`
- URL: `http://localhost:5000/parsers`
- Expected Status: `201`

Request Body:

```json
{
  "parser_name": "Parser_20260319_173226_09d5ac61"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "parser_id": 11
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_09d5ac61/switches`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_09d5ac61/switches`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_switches": 0,
  "switches": []
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/parsers/Parser_20260319_173226_09d5ac61/switches`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_09d5ac61/switches`
- Expected Status: `201`

Request Body:

```json
{
  "scope_id": 1,
  "switch_name": "Switch_20260319_173226_3a5383b7",
  "switch_option_ids": []
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_id": 3
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/parsers/Parser_20260319_173226_09d5ac61/switches`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_09d5ac61/switches`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_switches": 1,
  "switches": [
    {
      "scope_id": 1,
      "switch_id": 3,
      "switch_name": "Switch_20260319_173226_3a5383b7",
      "switch_option_ids": []
    }
  ]
}
```

#### Exchange 5

##### Request
- Method: `POST`
- Path: `/switches`
- URL: `http://localhost:5000/switches`
- Expected Status: `201`

Request Body:

```json
{
  "scope_id": 1,
  "switch_name": "Switch_20260319_173226_57d9a762",
  "switch_option_ids": []
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_id": 4
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/parsers/Parser_20260319_173226_09d5ac61/switches`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_09d5ac61/switches`
- Expected Status: `204`

Request Body:

```json
{
  "switch_id": 4
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_09d5ac61/switches`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_09d5ac61/switches`
- Expected Status: `204`

Request Body:

```json
{
  "switch_id": 3
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/switches/3`
- URL: `http://localhost:5000/switches/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/switches/4`
- URL: `http://localhost:5000/switches/4`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": [
    "Parser_20260319_173226_09d5ac61"
  ]
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/parsers/Parser_20260319_173226_09d5ac61`
- URL: `http://localhost:5000/parsers/Parser_20260319_173226_09d5ac61`
- Expected Status: `204`

Request Body:

_No body_

##### Response
- Status Code: `204`
- Duration: `7 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

### 26. `port_tuples_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `22 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/port_tuples`
- URL: `http://localhost:5000/port_tuples`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_port_tuples": 0,
  "port_tuples": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/port_tuples`
- URL: `http://localhost:5000/port_tuples`
- Expected Status: `201`

Request Body:

```json
{
  "number": 443,
  "tcp_or_udp": "tcp"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "port_tuple_id": 3
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/port_tuples/3`
- URL: `http://localhost:5000/port_tuples/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "number": 443,
  "port_tuple_id": 3,
  "tcp_or_udp": "tcp"
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/port_tuples/3`
- URL: `http://localhost:5000/port_tuples/3`
- Expected Status: `204`

Request Body:

```json
{
  "number": 53,
  "tcp_or_udp": "udp"
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/port_tuples/3`
- URL: `http://localhost:5000/port_tuples/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 27. `root_health`

- Status: **PASS**
- Exit Code: `0`
- Duration: `1 ms`
- HTTP Exchanges: `1`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/health`
- URL: `http://localhost:5000/health`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `1 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "status": "ok"
}
```

### 28. `root_index`

- Status: **PASS**
- Exit Code: `0`
- Duration: `1 ms`
- HTTP Exchanges: `1`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/`
- URL: `http://localhost:5000/`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `1 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "message": "Parsnip Parser Backend API",
  "try": [
    "/enums",
    "/enum_values",
    "/bitfields",
    "/objects",
    "/switches",
    "/switch_options",
    "/switch_actions",
    "/dependencies",
    "/parsers",
    "/port_tuples",
    "/scopes",
    "/user_types",
    "/copyright_entries"
  ]
}
```

### 29. `scopes_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `21 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/scopes`
- URL: `http://localhost:5000/scopes`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_scopes": 1,
  "scopes": [
    {
      "name": "general",
      "scope_id": 1
    }
  ]
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/scopes`
- URL: `http://localhost:5000/scopes`
- Expected Status: `201`

Request Body:

```json
{
  "name": "Scope_20260319_173226_a1b3b970"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "scope_id": 9
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/scopes/9`
- URL: `http://localhost:5000/scopes/9`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "name": "Scope_20260319_173226_a1b3b970",
  "scope_id": 9
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/scopes/9`
- URL: `http://localhost:5000/scopes/9`
- Expected Status: `204`

Request Body:

```json
{
  "name": "updated-scope"
}
```

##### Response
- Status Code: `204`
- Duration: `4 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/scopes/9`
- URL: `http://localhost:5000/scopes/9`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 30. `switch_actions_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `53 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/switch_actions`
- URL: `http://localhost:5000/switch_actions`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_switch_actions": 0,
  "switch_actions": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/switch_actions`
- URL: `http://localhost:5000/switch_actions`
- Expected Status: `201`

Request Body:

```json
{
  "switch_action_name": "SwitchAction_20260319_173226_50fed8f4",
  "switch_action_reference_type": "uint",
  "switch_action_scope": "general",
  "switch_action_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_action_id": 1
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/switch_actions/1`
- URL: `http://localhost:5000/switch_actions/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_action_id": 1,
  "switch_action_name": "SwitchAction_20260319_173226_50fed8f4",
  "switch_action_reference_type": "uint",
  "switch_action_scope": "general",
  "switch_action_type": "uint"
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/switch_actions/1`
- URL: `http://localhost:5000/switch_actions/1`
- Expected Status: `204`

Request Body:

```json
{
  "switch_action_name": "UpdatedAction",
  "switch_action_reference_type": "uint",
  "switch_action_scope": "general",
  "switch_action_type": "uint"
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/switch_actions/1`
- URL: `http://localhost:5000/switch_actions/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `32 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_switch_option_ids": []
}
```

### 31. `switch_options_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `34 ms`
- HTTP Exchanges: `7`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/switch_actions`
- URL: `http://localhost:5000/switch_actions`
- Expected Status: `201`

Request Body:

```json
{
  "switch_action_name": "SwitchAction_20260319_173226_37908871",
  "switch_action_reference_type": "uint",
  "switch_action_scope": "general",
  "switch_action_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_action_id": 2
}
```

#### Exchange 2

##### Request
- Method: `GET`
- Path: `/switch_options`
- URL: `http://localhost:5000/switch_options`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_switch_options": 0,
  "switch_options": []
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/switch_options`
- URL: `http://localhost:5000/switch_options`
- Expected Status: `201`

Request Body:

```json
{
  "action_id": 2,
  "switch_option_value": "1"
}
```

##### Response
- Status Code: `201`
- Duration: `7 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_option_id": 1
}
```

#### Exchange 4

##### Request
- Method: `GET`
- Path: `/switch_options/1`
- URL: `http://localhost:5000/switch_options/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "action_id": 2,
  "switch_option_id": 1,
  "switch_option_value": "1"
}
```

#### Exchange 5

##### Request
- Method: `PUT`
- Path: `/switch_options/1`
- URL: `http://localhost:5000/switch_options/1`
- Expected Status: `204`

Request Body:

```json
{
  "switch_option_value": "2"
}
```

##### Response
- Status Code: `204`
- Duration: `4 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `DELETE`
- Path: `/switch_options/1`
- URL: `http://localhost:5000/switch_options/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_switch_ids": []
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/switch_actions/2`
- URL: `http://localhost:5000/switch_actions/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_switch_option_ids": []
}
```

### 32. `switches_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `51 ms`
- HTTP Exchanges: `9`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/switches`
- URL: `http://localhost:5000/switches`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_switches": 0,
  "switches": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/switch_actions`
- URL: `http://localhost:5000/switch_actions`
- Expected Status: `201`

Request Body:

```json
{
  "switch_action_name": "SwitchAction_20260319_173226_e75648c4",
  "switch_action_reference_type": "uint",
  "switch_action_scope": "general",
  "switch_action_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_action_id": 3
}
```

#### Exchange 3

##### Request
- Method: `POST`
- Path: `/switch_options`
- URL: `http://localhost:5000/switch_options`
- Expected Status: `201`

Request Body:

```json
{
  "action_id": 3,
  "switch_option_value": "1"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_option_id": 2
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/switches`
- URL: `http://localhost:5000/switches`
- Expected Status: `201`

Request Body:

```json
{
  "scope_id": 1,
  "switch_name": "Switch_20260319_173226_e0cb4587",
  "switch_option_ids": [
    2
  ]
}
```

##### Response
- Status Code: `201`
- Duration: `8 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "switch_id": 5
}
```

#### Exchange 5

##### Request
- Method: `GET`
- Path: `/switches/5`
- URL: `http://localhost:5000/switches/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "scope_id": 1,
  "switch_id": 5,
  "switch_name": "Switch_20260319_173226_e0cb4587",
  "switch_option_ids": [
    2
  ]
}
```

#### Exchange 6

##### Request
- Method: `PUT`
- Path: `/switches/5`
- URL: `http://localhost:5000/switches/5`
- Expected Status: `204`

Request Body:

```json
{
  "switch_name": "UpdatedSwitch",
  "switch_option_ids": [
    2
  ]
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/switches/5`
- URL: `http://localhost:5000/switches/5`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

#### Exchange 8

##### Request
- Method: `DELETE`
- Path: `/switch_options/2`
- URL: `http://localhost:5000/switch_options/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_switch_ids": []
}
```

#### Exchange 9

##### Request
- Method: `DELETE`
- Path: `/switch_actions/3`
- URL: `http://localhost:5000/switch_actions/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_switch_option_ids": []
}
```

### 33. `until_conditionals_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `70 ms`
- HTTP Exchanges: `13`

#### Exchange 1

##### Request
- Method: `POST`
- Path: `/objects`
- URL: `http://localhost:5000/objects`
- Expected Status: `201`

Request Body:

```json
{
  "log_independently": true,
  "log_with_parent": false,
  "object_name": "Object_20260319_173226_bcafc046",
  "object_note": "Demo note",
  "object_reference": "Demo object",
  "scope_id": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_id": 10
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/objects/10/object_fields`
- URL: `http://localhost:5000/objects/10/object_fields`
- Expected Status: `201`

Request Body:

```json
{
  "object_field_name": "Field_20260319_173226_521caa6c",
  "object_field_offset": 0,
  "object_field_size": 8,
  "object_field_type": "uint"
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "object_field_id": 6
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/object_fields/6/until_conditionals`
- URL: `http://localhost:5000/object_fields/6/until_conditionals`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_until_conditionals": 0,
  "until_conditionals": []
}
```

#### Exchange 4

##### Request
- Method: `POST`
- Path: `/until_conditionals`
- URL: `http://localhost:5000/until_conditionals`
- Expected Status: `201`

Request Body:

```json
{
  "condition_type": "size",
  "indicator": "length",
  "minus": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "until_conditional_id": 1
}
```

#### Exchange 5

##### Request
- Method: `PUT`
- Path: `/object_fields/6/until_conditionals`
- URL: `http://localhost:5000/object_fields/6/until_conditionals`
- Expected Status: `204`

Request Body:

```json
{
  "until_conditional_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `6 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 6

##### Request
- Method: `GET`
- Path: `/object_fields/6/until_conditionals`
- URL: `http://localhost:5000/object_fields/6/until_conditionals`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_until_conditionals": 1,
  "until_conditionals": [
    {
      "condition_type": "size",
      "indicator": "length",
      "minus": 1,
      "until_conditional_id": 1
    }
  ]
}
```

#### Exchange 7

##### Request
- Method: `DELETE`
- Path: `/object_fields/6/until_conditionals`
- URL: `http://localhost:5000/object_fields/6/until_conditionals`
- Expected Status: `204`

Request Body:

```json
{
  "until_conditional_id": 1
}
```

##### Response
- Status Code: `204`
- Duration: `5 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 8

##### Request
- Method: `POST`
- Path: `/object_fields/6/until_conditionals`
- URL: `http://localhost:5000/object_fields/6/until_conditionals`
- Expected Status: `201`

Request Body:

```json
{
  "condition_type": "size",
  "indicator": "length",
  "minus": 1
}
```

##### Response
- Status Code: `201`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "until_conditional_id": 2
}
```

#### Exchange 9

##### Request
- Method: `GET`
- Path: `/until_conditionals/2`
- URL: `http://localhost:5000/until_conditionals/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "condition_type": "size",
  "indicator": "length",
  "minus": 1,
  "until_conditional_id": 2
}
```

#### Exchange 10

##### Request
- Method: `DELETE`
- Path: `/until_conditionals/2`
- URL: `http://localhost:5000/until_conditionals/2`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": [
    6
  ]
}
```

#### Exchange 11

##### Request
- Method: `DELETE`
- Path: `/until_conditionals/1`
- URL: `http://localhost:5000/until_conditionals/1`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_field_ids": []
}
```

#### Exchange 12

##### Request
- Method: `DELETE`
- Path: `/object_fields/6`
- URL: `http://localhost:5000/object_fields/6`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `6 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_object_ids": [
    10
  ]
}
```

#### Exchange 13

##### Request
- Method: `DELETE`
- Path: `/objects/10`
- URL: `http://localhost:5000/objects/10`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

### 34. `user_types_root`

- Status: **PASS**
- Exit Code: `0`
- Duration: `23 ms`
- HTTP Exchanges: `5`

#### Exchange 1

##### Request
- Method: `GET`
- Path: `/user_types`
- URL: `http://localhost:5000/user_types`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `4 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "num_user_types": 0,
  "user_types": []
}
```

#### Exchange 2

##### Request
- Method: `POST`
- Path: `/user_types`
- URL: `http://localhost:5000/user_types`
- Expected Status: `201`

Request Body:

```json
{
  "function_name": "fn",
  "return_type": "uint",
  "type_name": "UserType_20260319_173226_9500d041"
}
```

##### Response
- Status Code: `201`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "user_type_id": 3
}
```

#### Exchange 3

##### Request
- Method: `GET`
- Path: `/user_types/3`
- URL: `http://localhost:5000/user_types/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `3 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "function_name": "fn",
  "return_type": "uint",
  "type_name": "UserType_20260319_173226_9500d041",
  "user_type_id": 3
}
```

#### Exchange 4

##### Request
- Method: `PUT`
- Path: `/user_types/3`
- URL: `http://localhost:5000/user_types/3`
- Expected Status: `204`

Request Body:

```json
{
  "function_name": "fn",
  "return_type": "uint",
  "type_name": "UpdatedType"
}
```

##### Response
- Status Code: `204`
- Duration: `4 ms`
- Content-Type: `text/html; charset=utf-8`

Response Body:

_No body_

#### Exchange 5

##### Request
- Method: `DELETE`
- Path: `/user_types/3`
- URL: `http://localhost:5000/user_types/3`
- Expected Status: `200`

Request Body:

_No body_

##### Response
- Status Code: `200`
- Duration: `5 ms`
- Content-Type: `application/json`

Response Body:

```json
{
  "impacted_parser_names": []
}
```

All endpoint demos completed successfully.
