API Demo Results
Base URL: http://localhost:5000
Run at: 2026-02-19T17:16:11.596191+00:00

================================================================================
Demo: bitfield_fields_item
================================================================================

================================================================================
PUT/DELETE /bitfield-fields/<field_id>
================================================================================

--- REQUEST
POST /bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_5021adc8",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Bitfield 'Bitfield_20260219_171611_5021adc8' created successfully"
}

--- REQUEST
POST /bitfields/1/fields
Payload:
{
  "field_name": "BitfieldField_20260219_171611_f60c308b",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Bitfield field added successfully"
}

--- REQUEST
PUT /bitfield-fields/1
Payload:
{
  "field_name": "UpdatedField",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Bitfield field updated"
}
PUT:
{
  "message": "Bitfield field updated"
}

--- REQUEST
GET /bitfields/1/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "bitfield_id": 1,
    "ending_bit": 0,
    "field_description": null,
    "field_name": "UpdatedField",
    "field_note": null,
    "field_type": "uint",
    "id": 1,
    "reference_type": null,
    "starting_bit": 0
  }
]
Fields after update:
[
  {
    "bitfield_id": 1,
    "ending_bit": 0,
    "field_description": null,
    "field_name": "UpdatedField",
    "field_note": null,
    "field_type": "uint",
    "id": 1,
    "reference_type": null,
    "starting_bit": 0
  }
]

--- REQUEST
DELETE /bitfield-fields/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /bitfields/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: bitfield_fields_root
================================================================================

================================================================================
GET/POST /bitfields/<bitfield_id>/fields
================================================================================

--- REQUEST
POST /bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_aaf6df90",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Bitfield 'Bitfield_20260219_171611_aaf6df90' created successfully"
}

--- REQUEST
GET /bitfields/2/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /bitfields/2/fields
Payload:
{
  "field_name": "BitfieldField_20260219_171611_4715f85c",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Bitfield field added successfully"
}
POST payload:
{
  "field_name": "BitfieldField_20260219_171611_4715f85c",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}

--- REQUEST
GET /bitfields/2/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "bitfield_id": 2,
    "ending_bit": 0,
    "field_description": null,
    "field_name": "BitfieldField_20260219_171611_4715f85c",
    "field_note": null,
    "field_type": "uint",
    "id": 2,
    "reference_type": null,
    "starting_bit": 0
  }
]
After (verification):
[
  {
    "bitfield_id": 2,
    "ending_bit": 0,
    "field_description": null,
    "field_name": "BitfieldField_20260219_171611_4715f85c",
    "field_note": null,
    "field_type": "uint",
    "id": 2,
    "reference_type": null,
    "starting_bit": 0
  }
]

--- REQUEST
DELETE /bitfield-fields/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /bitfields/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: bitfields_download
================================================================================

================================================================================
GET /bitfields/download
================================================================================

--- REQUEST
POST /bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_4ac8dbd6",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Bitfield 'Bitfield_20260219_171611_4ac8dbd6' created successfully"
}

--- REQUEST
GET /bitfields/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<242 bytes>
Status: 200
Bytes: 242

--- REQUEST
DELETE /bitfields/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: bitfields_item
================================================================================

================================================================================
GET/PUT/DELETE /bitfields/<id>
================================================================================

--- REQUEST
POST /bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_19b428f4",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Bitfield 'Bitfield_20260219_171611_19b428f4' created successfully"
}

--- REQUEST
GET /bitfields/4
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "bitfield_name": "Bitfield_20260219_171611_19b428f4",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "endianness": "little",
  "fields": [],
  "id": 4
}
GET:
{
  "bitfield_name": "Bitfield_20260219_171611_19b428f4",
  "bitfield_note": "Demo note",
  "bitfield_reference": "Demo bitfield",
  "bitfield_size": 32,
  "endianness": "little",
  "fields": [],
  "id": 4
}

--- REQUEST
PUT /bitfields/4
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_19b428f4",
  "bitfield_reference": "Updated",
  "bitfield_note": "Updated",
  "bitfield_size": 16,
  "endianness": "big"
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Bitfield updated successfully"
}
PUT:
{
  "message": "Bitfield updated successfully"
}

--- REQUEST
GET /bitfields/4
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "bitfield_name": "Bitfield_20260219_171611_19b428f4",
  "bitfield_note": "Updated",
  "bitfield_reference": "Updated",
  "bitfield_size": 16,
  "endianness": "big",
  "fields": [],
  "id": 4
}
GET after update:
{
  "bitfield_name": "Bitfield_20260219_171611_19b428f4",
  "bitfield_note": "Updated",
  "bitfield_reference": "Updated",
  "bitfield_size": 16,
  "endianness": "big",
  "fields": [],
  "id": 4
}

--- REQUEST
DELETE /bitfields/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /bitfields/4
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Bitfield not found"
}
After delete (verification):
{
  "error": "Bitfield not found"
}

================================================================================
Demo: bitfields_root
================================================================================

================================================================================
GET/POST /bitfields
================================================================================

--- REQUEST
GET /bitfields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_24818460",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 5,
  "message": "Bitfield 'Bitfield_20260219_171611_24818460' created successfully"
}
POST payload:
{
  "bitfield_name": "Bitfield_20260219_171611_24818460",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}

--- REQUEST
GET /bitfields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "bitfield_name": "Bitfield_20260219_171611_24818460",
    "bitfield_note": "Demo note",
    "bitfield_reference": "Demo bitfield",
    "bitfield_size": 32,
    "endianness": "little",
    "fields": [],
    "id": 5
  }
]
After (verification):
[
  {
    "bitfield_name": "Bitfield_20260219_171611_24818460",
    "bitfield_note": "Demo note",
    "bitfield_reference": "Demo bitfield",
    "bitfield_size": 32,
    "endianness": "little",
    "fields": [],
    "id": 5
  }
]

--- REQUEST
DELETE /bitfields/5
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_bitfield_fields_item
================================================================================

================================================================================
GET/PUT/DELETE /configurations/<parser_name>/bitfields/<id>/fields/<field_id>
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171611_2945f878",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Configuration 'Config_20260219_171611_2945f878' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171611_2945f878/bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_3fa9c91a",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Bitfield 'Bitfield_20260219_171611_3fa9c91a' created successfully"
}

--- REQUEST
POST /bitfields/6/fields
Payload:
{
  "field_name": "BitfieldField_20260219_171611_f385bf1b",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Bitfield field added successfully"
}

--- REQUEST
GET /configurations/Config_20260219_171611_2945f878/bitfields/6/fields/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "bitfield_id": 6,
  "ending_bit": 0,
  "field_description": null,
  "field_name": "BitfieldField_20260219_171611_f385bf1b",
  "field_note": null,
  "field_type": "uint",
  "id": 3,
  "reference_type": null,
  "starting_bit": 0
}
GET:
{
  "bitfield_id": 6,
  "ending_bit": 0,
  "field_description": null,
  "field_name": "BitfieldField_20260219_171611_f385bf1b",
  "field_note": null,
  "field_type": "uint",
  "id": 3,
  "reference_type": null,
  "starting_bit": 0
}

--- REQUEST
PUT /configurations/Config_20260219_171611_2945f878/bitfields/6/fields/3
Payload:
{
  "field_name": "UpdatedField",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Bitfield field updated"
}
PUT:
{
  "message": "Bitfield field updated"
}

--- REQUEST
GET /configurations/Config_20260219_171611_2945f878/bitfields/6/fields/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "bitfield_id": 6,
  "ending_bit": 0,
  "field_description": null,
  "field_name": "UpdatedField",
  "field_note": null,
  "field_type": "uint",
  "id": 3,
  "reference_type": null,
  "starting_bit": 0
}
GET after update:
{
  "bitfield_id": 6,
  "ending_bit": 0,
  "field_description": null,
  "field_name": "UpdatedField",
  "field_note": null,
  "field_type": "uint",
  "id": 3,
  "reference_type": null,
  "starting_bit": 0
}

--- REQUEST
DELETE /configurations/Config_20260219_171611_2945f878/bitfields/6/fields/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /bitfields/6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171611_2945f878
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_bitfield_fields_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/bitfields/<id>/fields
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171611_94d7fe97",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Configuration 'Config_20260219_171611_94d7fe97' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171611_94d7fe97/bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_3a105262",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Bitfield 'Bitfield_20260219_171611_3a105262' created successfully"
}

--- REQUEST
GET /configurations/Config_20260219_171611_94d7fe97/bitfields/7/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171611_94d7fe97/bitfields/7/fields
Payload:
{
  "field_name": "BitfieldField_20260219_171611_9c4c75aa",
  "field_type": "uint",
  "starting_bit": 0,
  "ending_bit": 0
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Bitfield field added successfully"
}
POST:
{
  "id": 4,
  "message": "Bitfield field added successfully"
}

--- REQUEST
GET /configurations/Config_20260219_171611_94d7fe97/bitfields/7/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "bitfield_id": 7,
    "ending_bit": 0,
    "field_description": null,
    "field_name": "BitfieldField_20260219_171611_9c4c75aa",
    "field_note": null,
    "field_type": "uint",
    "id": 4,
    "reference_type": null,
    "starting_bit": 0
  }
]
After (verification):
[
  {
    "bitfield_id": 7,
    "ending_bit": 0,
    "field_description": null,
    "field_name": "BitfieldField_20260219_171611_9c4c75aa",
    "field_note": null,
    "field_type": "uint",
    "id": 4,
    "reference_type": null,
    "starting_bit": 0
  }
]

--- REQUEST
DELETE /bitfield-fields/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /bitfields/7
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171611_94d7fe97
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_bitfields_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/bitfields
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171611_c895dbd6",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Configuration 'Config_20260219_171611_c895dbd6' created successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171611_c895dbd6/bitfields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171611_c895dbd6/bitfields
Payload:
{
  "bitfield_name": "Bitfield_20260219_171611_da48df6a",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Bitfield 'Bitfield_20260219_171611_da48df6a' created successfully"
}
POST payload:
{
  "bitfield_name": "Bitfield_20260219_171611_da48df6a",
  "bitfield_reference": "Demo bitfield",
  "bitfield_note": "Demo note",
  "bitfield_size": 32,
  "endianness": "little"
}

--- REQUEST
GET /configurations/Config_20260219_171611_c895dbd6/bitfields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "bitfield_name": "Bitfield_20260219_171611_da48df6a",
    "bitfield_note": "Demo note",
    "bitfield_reference": "Demo bitfield",
    "bitfield_size": 32,
    "endianness": "little",
    "fields": [],
    "id": 8
  }
]
After (verification):
[
  {
    "bitfield_name": "Bitfield_20260219_171611_da48df6a",
    "bitfield_note": "Demo note",
    "bitfield_reference": "Demo bitfield",
    "bitfield_size": 32,
    "endianness": "little",
    "fields": [],
    "id": 8
  }
]

--- REQUEST
DELETE /bitfields/8
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171611_c895dbd6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_copyright
================================================================================

================================================================================
GET/POST /configuration/<id>/copyright
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171611_0443006e",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Configuration 'Config_20260219_171611_0443006e' created successfully."
}

--- REQUEST
GET /configuration/4/copyright
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "copyright": [],
  "number_of_copyright": 0
}
Before:
{
  "copyright": [],
  "number_of_copyright": 0
}

--- REQUEST
POST /configuration/4/copyright
Payload:
{
  "copyright_holder_name": "Demo Holder",
  "copyright_contact_email": "demo@example.com",
  "license": "MIT"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Copyright added"
}
POST:
{
  "id": 1,
  "message": "Copyright added"
}

--- REQUEST
GET /configuration/4/copyright
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "copyright": [
    {
      "copyright_contact_email": "demo@example.com",
      "copyright_holder_name": "Demo Holder",
      "id": 1,
      "license": "MIT"
    }
  ],
  "number_of_copyright": 1
}
After (verification):
{
  "copyright": [
    {
      "copyright_contact_email": "demo@example.com",
      "copyright_holder_name": "Demo Holder",
      "id": 1,
      "license": "MIT"
    }
  ],
  "number_of_copyright": 1
}

--- REQUEST
DELETE /configurations/Config_20260219_171611_0443006e
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_enums_download
================================================================================

================================================================================
GET /configurations/<parser_name>/enums/download
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171611_228ed961",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 5,
  "message": "Configuration 'Config_20260219_171611_228ed961' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171611_228ed961/enums
Payload:
{
  "enum_name": "Enum_20260219_171611_4f7e90e4",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Enum created"
}

--- REQUEST
GET /configurations/Config_20260219_171611_228ed961/enums/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<220 bytes>
Status: 200
Bytes: 220

--- REQUEST
DELETE /enums/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /parsers/Config_20260219_171611_228ed961
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171611_228ed961
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_enums_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/enums
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_def36a38",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Configuration 'Config_20260219_171612_def36a38' created successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_def36a38/enums
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [],
  "number_of_enums": 0
}
Before:
{
  "enums": [],
  "number_of_enums": 0
}

--- REQUEST
POST /configurations/Config_20260219_171612_def36a38/enums
Payload:
{
  "enum_name": "Enum_20260219_171612_e7af31d8",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Enum created"
}
POST payload:
{
  "enum_name": "Enum_20260219_171612_e7af31d8",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}

--- REQUEST
GET /configurations/Config_20260219_171612_def36a38/enums
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 2,
      "enum_name": "Enum_20260219_171612_e7af31d8",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "parser_id": 2
    }
  ],
  "number_of_enums": 1
}
After (verification):
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 2,
      "enum_name": "Enum_20260219_171612_e7af31d8",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "parser_id": 2
    }
  ],
  "number_of_enums": 1
}

--- REQUEST
DELETE /enums/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /parsers/Config_20260219_171612_def36a38
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_def36a38
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_enums_values
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/enums/<id>/values
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_63b82e74",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Configuration 'Config_20260219_171612_63b82e74' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_63b82e74/enums
Payload:
{
  "enum_name": "Enum_20260219_171612_8d3d950e",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Enum created"
}

--- REQUEST
GET /configurations/Config_20260219_171612_63b82e74/enums/3/values
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}
Before:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}

--- REQUEST
POST /configurations/Config_20260219_171612_63b82e74/enums/3/values
Payload:
{
  "enum_field_name": "EnumValue_20260219_171612_8bae47c3",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Enum value created"
}
POST:
{
  "id": 1,
  "message": "Enum value created"
}

--- REQUEST
GET /configurations/Config_20260219_171612_63b82e74/enums/3/values
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [
    {
      "enum_field_id": 1,
      "enum_field_name": "EnumValue_20260219_171612_8bae47c3",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 3,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}
After (verification):
{
  "enumvalues": [
    {
      "enum_field_id": 1,
      "enum_field_name": "EnumValue_20260219_171612_8bae47c3",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 3,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_63b82e74/enums/3/values/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /parsers/Config_20260219_171612_63b82e74
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_63b82e74
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_enums_values_bulk
================================================================================

================================================================================
POST /configurations/<parser_name>/enums/<id>/values/bulk
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_e7f18914",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Configuration 'Config_20260219_171612_e7f18914' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_e7f18914/enums
Payload:
{
  "enum_name": "Enum_20260219_171612_b2994285",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Enum created"
}

--- REQUEST
POST /configurations/Config_20260219_171612_e7f18914/enums/4/values/bulk
Payload:
{
  "values": [
    {
      "enum_field_name": "EnumValue_20260219_171612_f509693c",
      "enum_field_value": "1",
      "enum_log_value": "ENUM_ONE",
      "enum_field_note": "Demo enum value"
    },
    {
      "enum_field_name": "EnumValue_20260219_171612_294bee5e",
      "enum_field_value": "1",
      "enum_log_value": "ENUM_ONE",
      "enum_field_note": "Demo enum value"
    }
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "count": 2,
  "ids": [
    2,
    3
  ],
  "message": "Successfully imported 2 enum values"
}
POST:
{
  "count": 2,
  "ids": [
    2,
    3
  ],
  "message": "Successfully imported 2 enum values"
}

--- REQUEST
GET /configurations/Config_20260219_171612_e7f18914/enums/4/values
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [
    {
      "enum_field_id": 2,
      "enum_field_name": "EnumValue_20260219_171612_f509693c",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 4,
      "enum_log_value": "ENUM_ONE"
    },
    {
      "enum_field_id": 3,
      "enum_field_name": "EnumValue_20260219_171612_294bee5e",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 4,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 2
}
After (verification):
{
  "enumvalues": [
    {
      "enum_field_id": 2,
      "enum_field_name": "EnumValue_20260219_171612_f509693c",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 4,
      "enum_log_value": "ENUM_ONE"
    },
    {
      "enum_field_id": 3,
      "enum_field_name": "EnumValue_20260219_171612_294bee5e",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 4,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 2
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_e7f18914/enums/4/values/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_e7f18914/enums/4/values/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /parsers/Config_20260219_171612_e7f18914
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_e7f18914
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_enums_values_item
================================================================================

================================================================================
GET/PUT/DELETE /configurations/<parser_name>/enums/<id>/values/<value_id>
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_f7c2bb54",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 9,
  "message": "Configuration 'Config_20260219_171612_f7c2bb54' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_f7c2bb54/enums
Payload:
{
  "enum_name": "Enum_20260219_171612_a82a4a62",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 5,
  "message": "Enum created"
}

--- REQUEST
POST /enums/5/enumvalues
Payload:
{
  "enum_field_name": "EnumValue_20260219_171612_d48feb26",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Enum value created"
}

--- REQUEST
GET /configurations/Config_20260219_171612_f7c2bb54/enums/5/values/4
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enum_field_id": 4,
  "enum_field_name": "EnumValue_20260219_171612_d48feb26",
  "enum_field_note": "Demo enum value",
  "enum_field_value": "1",
  "enum_id": 5,
  "enum_log_value": "ENUM_ONE"
}
GET:
{
  "enum_field_id": 4,
  "enum_field_name": "EnumValue_20260219_171612_d48feb26",
  "enum_field_note": "Demo enum value",
  "enum_field_value": "1",
  "enum_id": 5,
  "enum_log_value": "ENUM_ONE"
}

--- REQUEST
PUT /configurations/Config_20260219_171612_f7c2bb54/enums/5/values/4
Payload:
{
  "enum_field_name": "EnumValue_20260219_171612_d48feb26",
  "enum_field_value": "9",
  "enum_log_value": "ENUM_NINE",
  "enum_field_note": "Updated"
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Enum value updated"
}
PUT:
{
  "message": "Enum value updated"
}

--- REQUEST
GET /configurations/Config_20260219_171612_f7c2bb54/enums/5/values/4
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enum_field_id": 4,
  "enum_field_name": "EnumValue_20260219_171612_d48feb26",
  "enum_field_note": "Updated",
  "enum_field_value": "9",
  "enum_id": 5,
  "enum_log_value": "ENUM_NINE"
}
GET after update:
{
  "enum_field_id": 4,
  "enum_field_name": "EnumValue_20260219_171612_d48feb26",
  "enum_field_note": "Updated",
  "enum_field_value": "9",
  "enum_id": 5,
  "enum_log_value": "ENUM_NINE"
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_f7c2bb54/enums/5/values/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/5
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /parsers/Config_20260219_171612_f7c2bb54
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_f7c2bb54
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_object_fields_bulk
================================================================================

================================================================================
POST /configurations/<parser_name>/objects/<object_id>/fields/bulk
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_ea363e7d",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 10,
  "message": "Configuration 'Config_20260219_171612_ea363e7d' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_ea363e7d/objects
Payload:
{
  "name": "Object_20260219_171612_e5466e2c",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Object 'Object_20260219_171612_e5466e2c' added successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_ea363e7d/objects/1/fields/bulk
Payload:
{
  "fields": [
    {
      "offset": 0,
      "name": "Field_20260219_171612_c7469a4e",
      "type": "uint",
      "size": 8
    },
    {
      "offset": 0,
      "name": "Field_20260219_171612_4636604f",
      "type": "uint",
      "size": 8
    }
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "count": 2,
  "ids": [
    1,
    2
  ],
  "message": "Successfully imported 2 object fields"
}
POST:
{
  "count": 2,
  "ids": [
    1,
    2
  ],
  "message": "Successfully imported 2 object fields"
}

--- REQUEST
GET /configurations/Config_20260219_171612_ea363e7d/objects/1/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "additional_inputs": null,
    "conditional_fields": [],
    "description": null,
    "element_type": null,
    "id": 1,
    "inputs": null,
    "name": "Field_20260219_171612_c7469a4e",
    "notes": null,
    "object_id": 1,
    "offset": 0,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  },
  {
    "additional_inputs": null,
    "conditional_fields": [],
    "description": null,
    "element_type": null,
    "id": 2,
    "inputs": null,
    "name": "Field_20260219_171612_4636604f",
    "notes": null,
    "object_id": 1,
    "offset": 0,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  }
]
After (verification):
[
  {
    "additional_inputs": null,
    "conditional_fields": [],
    "description": null,
    "element_type": null,
    "id": 1,
    "inputs": null,
    "name": "Field_20260219_171612_c7469a4e",
    "notes": null,
    "object_id": 1,
    "offset": 0,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  },
  {
    "additional_inputs": null,
    "conditional_fields": [],
    "description": null,
    "element_type": null,
    "id": 2,
    "inputs": null,
    "name": "Field_20260219_171612_4636604f",
    "notes": null,
    "object_id": 1,
    "offset": 0,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  }
]

--- REQUEST
DELETE /object-fields/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /object-fields/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171612_e5466e2c
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_ea363e7d
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_object_fields_item
================================================================================

================================================================================
GET/PUT/DELETE /configurations/<parser_name>/objects/<object_id>/fields/<field_id>
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_7b644232",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 11,
  "message": "Configuration 'Config_20260219_171612_7b644232' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_7b644232/objects
Payload:
{
  "name": "Object_20260219_171612_914aec76",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Object 'Object_20260219_171612_914aec76' added successfully."
}

--- REQUEST
POST /objects/2/fields
Payload:
{
  "offset": 0,
  "name": "Field_20260219_171612_3586cba0",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Object field added successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_7b644232/objects/2/fields/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "additional_inputs": null,
  "conditional_fields": [],
  "description": null,
  "element_type": null,
  "id": 3,
  "inputs": null,
  "name": "Field_20260219_171612_3586cba0",
  "notes": null,
  "object_id": 2,
  "offset": 0,
  "reference_scope": null,
  "reference_type": null,
  "size": 8,
  "type": "uint",
  "until_condition": null
}
GET:
{
  "additional_inputs": null,
  "conditional_fields": [],
  "description": null,
  "element_type": null,
  "id": 3,
  "inputs": null,
  "name": "Field_20260219_171612_3586cba0",
  "notes": null,
  "object_id": 2,
  "offset": 0,
  "reference_scope": null,
  "reference_type": null,
  "size": 8,
  "type": "uint",
  "until_condition": null
}

--- REQUEST
PUT /configurations/Config_20260219_171612_7b644232/objects/2/fields/3
Payload:
{
  "offset": 0,
  "name": "UpdatedField",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Object field updated successfully."
}
PUT:
{
  "message": "Object field updated successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_7b644232/objects/2/fields/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "additional_inputs": null,
  "conditional_fields": [],
  "description": null,
  "element_type": null,
  "id": 3,
  "inputs": null,
  "name": "UpdatedField",
  "notes": null,
  "object_id": 2,
  "offset": 0,
  "reference_scope": null,
  "reference_type": null,
  "size": 8,
  "type": "uint",
  "until_condition": null
}
GET after update:
{
  "additional_inputs": null,
  "conditional_fields": [],
  "description": null,
  "element_type": null,
  "id": 3,
  "inputs": null,
  "name": "UpdatedField",
  "notes": null,
  "object_id": 2,
  "offset": 0,
  "reference_scope": null,
  "reference_type": null,
  "size": 8,
  "type": "uint",
  "until_condition": null
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_7b644232/objects/2/fields/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171612_914aec76
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_7b644232
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_object_fields_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/objects/<object_id>/fields
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_f445c6fa",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 12,
  "message": "Configuration 'Config_20260219_171612_f445c6fa' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_f445c6fa/objects
Payload:
{
  "name": "Object_20260219_171612_e94d27a8",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Object 'Object_20260219_171612_e94d27a8' added successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_f445c6fa/objects/3/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171612_f445c6fa/objects/3/fields
Payload:
{
  "offset": 0,
  "name": "Field_20260219_171612_29565e11",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Object field added successfully."
}
POST:
{
  "id": 4,
  "message": "Object field added successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_f445c6fa/objects/3/fields
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "additional_inputs": null,
    "conditional_fields": [],
    "description": null,
    "element_type": null,
    "id": 4,
    "inputs": null,
    "name": "Field_20260219_171612_29565e11",
    "notes": null,
    "object_id": 3,
    "offset": 0,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  }
]
After (verification):
[
  {
    "additional_inputs": null,
    "conditional_fields": [],
    "description": null,
    "element_type": null,
    "id": 4,
    "inputs": null,
    "name": "Field_20260219_171612_29565e11",
    "notes": null,
    "object_id": 3,
    "offset": 0,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  }
]

--- REQUEST
DELETE /object-fields/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171612_e94d27a8
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_f445c6fa
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_object_switches_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/objects/<object_id>/switches
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_eac442db",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 13,
  "message": "Configuration 'Config_20260219_171612_eac442db' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_eac442db/objects
Payload:
{
  "name": "Object_20260219_171612_c61a7f06",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Object 'Object_20260219_171612_c61a7f06' added successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_eac442db/objects/4/switches
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171612_eac442db/objects/4/switches
Payload:
{
  "name": "Switch_20260219_171612_9f70e8f0",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Switch created"
}
POST payload:
{
  "name": "Switch_20260219_171612_9f70e8f0",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}

--- REQUEST
GET /configurations/Config_20260219_171612_eac442db/objects/4/switches
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "default_action": {
      "description": null,
      "element_type": null,
      "id": 1,
      "name": "DefaultAction",
      "notes": null,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": 1,
      "type": "uint",
      "until_condition": null
    },
    "id": 1,
    "name": "Switch_20260219_171612_9f70e8f0",
    "until_condition": null
  }
]
After (verification):
[
  {
    "default_action": {
      "description": null,
      "element_type": null,
      "id": 1,
      "name": "DefaultAction",
      "notes": null,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": 1,
      "type": "uint",
      "until_condition": null
    },
    "id": 1,
    "name": "Switch_20260219_171612_9f70e8f0",
    "until_condition": null
  }
]

--- REQUEST
DELETE /switches/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171612_c61a7f06
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_eac442db
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_objects_download
================================================================================

================================================================================
GET /configurations/<parser_name>/objects/download
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_6b6dbb2b",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 14,
  "message": "Configuration 'Config_20260219_171612_6b6dbb2b' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_6b6dbb2b/objects
Payload:
{
  "name": "Object_20260219_171612_05fc96dd",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 5,
  "message": "Object 'Object_20260219_171612_05fc96dd' added successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_6b6dbb2b/objects/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<289 bytes>
Status: 200
Bytes: 289

--- REQUEST
DELETE /objects/Object_20260219_171612_05fc96dd
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_6b6dbb2b
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_objects_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/objects
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_4f795107",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 15,
  "message": "Configuration 'Config_20260219_171612_4f795107' created successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_4f795107/objects
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171612_4f795107/objects
Payload:
{
  "name": "Object_20260219_171612_c0400727",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Object 'Object_20260219_171612_c0400727' added successfully."
}
POST payload:
{
  "name": "Object_20260219_171612_c0400727",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}

--- REQUEST
GET /configurations/Config_20260219_171612_4f795107/objects
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  "Object_20260219_171612_c0400727"
]
After (verification):
[
  "Object_20260219_171612_c0400727"
]

--- REQUEST
DELETE /objects/Object_20260219_171612_c0400727
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_4f795107
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_port_tuple
================================================================================

================================================================================
GET/POST /configuration/<id>/port_tuple
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_0ac74226",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 16,
  "message": "Configuration 'Config_20260219_171612_0ac74226' created successfully."
}

--- REQUEST
GET /configuration/16/port_tuple
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_port_tuples": 0,
  "port_tuples": []
}
Before:
{
  "number_of_port_tuples": 0,
  "port_tuples": []
}

--- REQUEST
POST /configuration/16/port_tuple
Payload:
{
  "protocol": "tcp",
  "port": 8080
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Port tuple added"
}
POST:
{
  "id": 1,
  "message": "Port tuple added"
}

--- REQUEST
GET /configuration/16/port_tuple
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_port_tuples": 1,
  "port_tuples": [
    {
      "id": 1,
      "port": 8080,
      "protocol": "tcp"
    }
  ]
}
After (verification):
{
  "number_of_port_tuples": 1,
  "port_tuples": [
    {
      "id": 1,
      "port": 8080,
      "protocol": "tcp"
    }
  ]
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_0ac74226
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_scope
================================================================================

================================================================================
GET/POST /configuration/<id>/scope
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_57b159de",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 17,
  "message": "Configuration 'Config_20260219_171612_57b159de' created successfully."
}

--- REQUEST
GET /configuration/17/scope
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_scopes": 0,
  "scopes": []
}
Before:
{
  "number_of_scopes": 0,
  "scopes": []
}

--- REQUEST
POST /configuration/17/scope
Payload:
{
  "name": "demo"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Scope added"
}
POST:
{
  "id": 1,
  "message": "Scope added"
}

--- REQUEST
GET /configuration/17/scope
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_scopes": 1,
  "scopes": [
    {
      "id": 1,
      "name": "demo"
    }
  ]
}
After (verification):
{
  "number_of_scopes": 1,
  "scopes": [
    {
      "id": 1,
      "name": "demo"
    }
  ]
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_57b159de
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_switch_dependencies_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/dependencies
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_f2f14d9a",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 18,
  "message": "Configuration 'Config_20260219_171612_f2f14d9a' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_f2f14d9a/objects
Payload:
{
  "name": "Object_20260219_171612_ee97e8e2",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Object 'Object_20260219_171612_ee97e8e2' added successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_f2f14d9a/objects/7/switches
Payload:
{
  "name": "Switch_20260219_171612_fccabe56",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Switch created"
}

--- REQUEST
GET /configurations/Config_20260219_171612_f2f14d9a/objects/7/switches/2/dependencies
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171612_f2f14d9a/objects/7/switches/2/dependencies
Payload:
{
  "name": "SwitchDep_20260219_171612_06c1473c",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Switch dependency added"
}
POST:
{
  "id": 1,
  "message": "Switch dependency added"
}

--- REQUEST
GET /configurations/Config_20260219_171612_f2f14d9a/objects/7/switches/2/dependencies
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "id": 1,
    "name": "SwitchDep_20260219_171612_06c1473c",
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint"
  }
]
After (verification):
[
  {
    "id": 1,
    "name": "SwitchDep_20260219_171612_06c1473c",
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint"
  }
]

--- REQUEST
DELETE /switch-dependencies/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /switches/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171612_ee97e8e2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_f2f14d9a
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_switch_options_root
================================================================================

================================================================================
GET/POST /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/options
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_01a526cd",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 19,
  "message": "Configuration 'Config_20260219_171612_01a526cd' created successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_01a526cd/objects
Payload:
{
  "name": "Object_20260219_171612_07a5a9ea",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Object 'Object_20260219_171612_07a5a9ea' added successfully."
}

--- REQUEST
POST /configurations/Config_20260219_171612_01a526cd/objects/8/switches
Payload:
{
  "name": "Switch_20260219_171612_36b212e9",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Switch created"
}

--- REQUEST
GET /configurations/Config_20260219_171612_01a526cd/objects/8/switches/3/options
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations/Config_20260219_171612_01a526cd/objects/8/switches/3/options
Payload:
{
  "value": "1",
  "action_name": "OptionAction",
  "action_type": "uint",
  "action_size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "Switch option added"
}
POST:
{
  "id": 1,
  "message": "Switch option added"
}

--- REQUEST
GET /configurations/Config_20260219_171612_01a526cd/objects/8/switches/3/options
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "action_description": null,
    "action_name": "OptionAction",
    "action_notes": null,
    "action_size": 8,
    "action_type": "uint",
    "element_type": null,
    "id": 1,
    "reference_scope": null,
    "reference_type": null,
    "until_condition": null,
    "value": "1"
  }
]
After (verification):
[
  {
    "action_description": null,
    "action_name": "OptionAction",
    "action_notes": null,
    "action_size": 8,
    "action_type": "uint",
    "element_type": null,
    "id": 1,
    "reference_scope": null,
    "reference_type": null,
    "until_condition": null,
    "value": "1"
  }
]

--- REQUEST
DELETE /switch-options/1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /switches/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171612_07a5a9ea
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171612_01a526cd
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: config_user_types
================================================================================

================================================================================
GET/POST /configuration/<id>/user_types
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_b34175d5",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 20,
  "message": "Configuration 'Config_20260219_171612_b34175d5' created successfully."
}

--- REQUEST
GET /configuration/20/user_types
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_user_types": 0,
  "user_types": []
}
Before:
{
  "number_of_user_types": 0,
  "user_types": []
}

--- REQUEST
POST /configuration/20/user_types
Payload:
{
  "type_name": "DemoType",
  "func_name": "demo_fn",
  "return_type": "uint"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 1,
  "message": "User type added"
}
POST:
{
  "id": 1,
  "message": "User type added"
}

--- REQUEST
GET /configuration/20/user_types
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_user_types": 1,
  "user_types": [
    {
      "id": 1,
      "return_type": "uint",
      "type_name": "DemoType"
    }
  ]
}
After (verification):
{
  "number_of_user_types": 1,
  "user_types": [
    {
      "id": 1,
      "return_type": "uint",
      "type_name": "DemoType"
    }
  ]
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_b34175d5
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: configurations_download
================================================================================

================================================================================
GET /configurations/<parser_name>/download
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_06a629cc",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 21,
  "message": "Configuration 'Config_20260219_171612_06a629cc' created successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_06a629cc/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<301 bytes>
Status: 200
Bytes: 301

--- REQUEST
DELETE /configurations/Config_20260219_171612_06a629cc
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: configurations_item
================================================================================

================================================================================
GET/PUT/DELETE /configurations/<parser_name>
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_24439ac6",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 22,
  "message": "Configuration 'Config_20260219_171612_24439ac6' created successfully."
}

--- REQUEST
GET /configurations/Config_20260219_171612_24439ac6
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "conversion_file": null,
  "copyright": [],
  "entry_point": "parse_demo",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "id": 22,
  "long_description": "",
  "parser_name": "Config_20260219_171612_24439ac6",
  "port_tuples": [],
  "scope": [],
  "short_description": "",
  "signature_file": null,
  "user_types": [],
  "uses_layer_2": false,
  "uses_tcp_ip": true,
  "uses_udp": false
}
GET:
{
  "conversion_file": null,
  "copyright": [],
  "entry_point": "parse_demo",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "id": 22,
  "long_description": "",
  "parser_name": "Config_20260219_171612_24439ac6",
  "port_tuples": [],
  "scope": [],
  "short_description": "",
  "signature_file": null,
  "user_types": [],
  "uses_layer_2": false,
  "uses_tcp_ip": true,
  "uses_udp": false
}

--- REQUEST
PUT /configurations/Config_20260219_171612_24439ac6
Payload:
{
  "entry_point": "parse_updated",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general",
    "demo"
  ]
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Configuration updated."
}
PUT:
{
  "message": "Configuration updated."
}

--- REQUEST
GET /configurations/Config_20260219_171612_24439ac6
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "conversion_file": null,
  "copyright": [],
  "entry_point": "parse_updated",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "id": 22,
  "long_description": "",
  "parser_name": "Config_20260219_171612_24439ac6",
  "port_tuples": [],
  "scope": [],
  "short_description": "",
  "signature_file": null,
  "user_types": [],
  "uses_layer_2": false,
  "uses_tcp_ip": true,
  "uses_udp": false
}
GET after update:
{
  "conversion_file": null,
  "copyright": [],
  "entry_point": "parse_updated",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "id": 22,
  "long_description": "",
  "parser_name": "Config_20260219_171612_24439ac6",
  "port_tuples": [],
  "scope": [],
  "short_description": "",
  "signature_file": null,
  "user_types": [],
  "uses_layer_2": false,
  "uses_tcp_ip": true,
  "uses_udp": false
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_24439ac6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /configurations/Config_20260219_171612_24439ac6
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Configuration not found"
}
After delete (verification):
{
  "error": "Configuration not found"
}

================================================================================
Demo: configurations_root
================================================================================

================================================================================
GET/POST /configurations
================================================================================

--- REQUEST
GET /configurations
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_cadbc543",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 23,
  "message": "Configuration 'Config_20260219_171612_cadbc543' created successfully."
}

--- REQUEST
GET /configurations
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "conversion_file": null,
    "copyright": [],
    "entry_point": "parse_demo",
    "ethernet_protocol_number": null,
    "gitignore": null,
    "id": 23,
    "long_description": "",
    "parser_name": "Config_20260219_171612_cadbc543",
    "port_tuples": [],
    "scope": [],
    "short_description": "",
    "signature_file": null,
    "user_types": [],
    "uses_layer_2": false,
    "uses_tcp_ip": true,
    "uses_udp": false
  }
]
After (verification):
[
  {
    "conversion_file": null,
    "copyright": [],
    "entry_point": "parse_demo",
    "ethernet_protocol_number": null,
    "gitignore": null,
    "id": 23,
    "long_description": "",
    "parser_name": "Config_20260219_171612_cadbc543",
    "port_tuples": [],
    "scope": [],
    "short_description": "",
    "signature_file": null,
    "user_types": [],
    "uses_layer_2": false,
    "uses_tcp_ip": true,
    "uses_udp": false
  }
]

--- REQUEST
DELETE /configurations/Config_20260219_171612_cadbc543
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /configurations
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
After cleanup (verification):
[]

================================================================================
Demo: copyright_root
================================================================================

================================================================================
GET/POST /copyright
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171612_9d8939c9",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 24,
  "message": "Configuration 'Config_20260219_171612_9d8939c9' created successfully."
}

--- REQUEST
GET /copyright
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "copyright": [],
  "number_of_copyright": 0
}
Before:
{
  "copyright": [],
  "number_of_copyright": 0
}

--- REQUEST
POST /copyright
Payload:
{
  "copyright_holder_name": "Demo Holder",
  "copyright_contact_email": "demo@example.com",
  "license": "MIT",
  "configuration_id": 24
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Copyright created"
}
POST payload:
{
  "copyright_holder_name": "Demo Holder",
  "copyright_contact_email": "demo@example.com",
  "license": "MIT",
  "configuration_id": 24
}

--- REQUEST
GET /copyright
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "copyright": [
    {
      "copyright_contact_email": "demo@example.com",
      "copyright_holder_name": "Demo Holder",
      "id": 2,
      "license": "MIT"
    }
  ],
  "number_of_copyright": 1
}
After (verification):
{
  "copyright": [
    {
      "copyright_contact_email": "demo@example.com",
      "copyright_holder_name": "Demo Holder",
      "id": 2,
      "license": "MIT"
    }
  ],
  "number_of_copyright": 1
}

--- REQUEST
DELETE /configurations/Config_20260219_171612_9d8939c9
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: enums_download
================================================================================

================================================================================
GET /enums/download
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171612_e443d7f1",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Enum created"
}

--- REQUEST
GET /enums/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<220 bytes>
Status: 200
Bytes: 220

--- REQUEST
DELETE /enums/6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: enums_enumvalues
================================================================================

================================================================================
GET/POST /enums/<id>/enumvalues
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171612_c20029f5",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Enum created"
}

--- REQUEST
GET /enums/7/enumvalues
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}
Before:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}

--- REQUEST
POST /enums/7/enumvalues
Payload:
{
  "enum_field_name": "EnumValue_20260219_171612_99d8e87e",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 5,
  "message": "Enum value created"
}
POST payload:
{
  "enum_field_name": "EnumValue_20260219_171612_99d8e87e",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value"
}

--- REQUEST
GET /enums/7/enumvalues
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [
    {
      "enum_field_id": 5,
      "enum_field_name": "EnumValue_20260219_171612_99d8e87e",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 7,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}
After (verification):
{
  "enumvalues": [
    {
      "enum_field_id": 5,
      "enum_field_name": "EnumValue_20260219_171612_99d8e87e",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 7,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}

--- REQUEST
DELETE /enumvalues/5
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/7
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: enums_item
================================================================================

================================================================================
GET/PUT/DELETE /enums/<id>
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171612_f3d5b323",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Enum created"
}

--- REQUEST
GET /enums/8
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enum_endianness": "little",
  "enum_id": 8,
  "enum_name": "Enum_20260219_171612_f3d5b323",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "parser_id": null
}
GET:
{
  "enum_endianness": "little",
  "enum_id": 8,
  "enum_name": "Enum_20260219_171612_f3d5b323",
  "enum_notes": "Demo notes",
  "enum_reference": "Demo reference",
  "enum_size": 8,
  "parser_id": null
}

--- REQUEST
PUT /enums/8
Payload:
{
  "enum_name": "Enum_20260219_171612_f3d5b323",
  "enum_reference": "Updated",
  "enum_notes": "Updated notes",
  "enum_size": 16,
  "enum_endianness": "big"
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Enum updated"
}
PUT:
{
  "message": "Enum updated"
}

--- REQUEST
GET /enums/8
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enum_endianness": "big",
  "enum_id": 8,
  "enum_name": "Enum_20260219_171612_f3d5b323",
  "enum_notes": "Updated notes",
  "enum_reference": "Updated",
  "enum_size": 16,
  "parser_id": null
}
GET after update:
{
  "enum_endianness": "big",
  "enum_id": 8,
  "enum_name": "Enum_20260219_171612_f3d5b323",
  "enum_notes": "Updated notes",
  "enum_reference": "Updated",
  "enum_size": 16,
  "parser_id": null
}

--- REQUEST
DELETE /enums/8
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /enums/8
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Enum not found"
}
After delete (verification):
{
  "error": "Enum not found"
}

================================================================================
Demo: enums_root
================================================================================

================================================================================
GET/POST /enums
================================================================================

--- REQUEST
GET /enums
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [],
  "number_of_enums": 0
}
Before:
{
  "enums": [],
  "number_of_enums": 0
}

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171612_d01fdc28",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 9,
  "message": "Enum created"
}
POST payload:
{
  "enum_name": "Enum_20260219_171612_d01fdc28",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}

--- REQUEST
GET /enums
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 9,
      "enum_name": "Enum_20260219_171612_d01fdc28",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "parser_id": null
    }
  ],
  "number_of_enums": 1
}
After (verification):
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 9,
      "enum_name": "Enum_20260219_171612_d01fdc28",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "parser_id": null
    }
  ],
  "number_of_enums": 1
}

--- REQUEST
DELETE /enums/9
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: enums_values_alias
================================================================================

================================================================================
GET/POST /enums/<id>/values (alias)
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171612_4922fa48",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 10,
  "message": "Enum created"
}

--- REQUEST
GET /enums/10/values
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}
Before:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}

--- REQUEST
POST /enums/10/values
Payload:
{
  "enum_field_name": "EnumValue_20260219_171612_6706a592",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Enum value created"
}
POST:
{
  "id": 6,
  "message": "Enum value created"
}

--- REQUEST
GET /enums/10/values
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [
    {
      "enum_field_id": 6,
      "enum_field_name": "EnumValue_20260219_171612_6706a592",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 10,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}
After (verification):
{
  "enumvalues": [
    {
      "enum_field_id": 6,
      "enum_field_name": "EnumValue_20260219_171612_6706a592",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 10,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}

--- REQUEST
DELETE /enumvalues/6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/10
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: enums_values_bulk
================================================================================

================================================================================
POST /enums/<id>/values/bulk
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171612_507d8cbc",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 11,
  "message": "Enum created"
}

--- REQUEST
POST /enums/11/values/bulk
Payload:
{
  "values": [
    {
      "enum_field_name": "EnumValue_20260219_171613_ddccd1ca",
      "enum_field_value": "1",
      "enum_log_value": "ENUM_ONE",
      "enum_field_note": "Demo enum value"
    },
    {
      "enum_field_name": "EnumValue_20260219_171613_466e2c82",
      "enum_field_value": "1",
      "enum_log_value": "ENUM_ONE",
      "enum_field_note": "Demo enum value"
    }
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "count": 2,
  "ids": [
    7,
    8
  ],
  "message": "Successfully imported 2 enum values"
}
POST:
{
  "count": 2,
  "ids": [
    7,
    8
  ],
  "message": "Successfully imported 2 enum values"
}

--- REQUEST
GET /enums/11/values
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [
    {
      "enum_field_id": 7,
      "enum_field_name": "EnumValue_20260219_171613_ddccd1ca",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 11,
      "enum_log_value": "ENUM_ONE"
    },
    {
      "enum_field_id": 8,
      "enum_field_name": "EnumValue_20260219_171613_466e2c82",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 11,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 2
}
After (verification):
{
  "enumvalues": [
    {
      "enum_field_id": 7,
      "enum_field_name": "EnumValue_20260219_171613_ddccd1ca",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 11,
      "enum_log_value": "ENUM_ONE"
    },
    {
      "enum_field_id": 8,
      "enum_field_name": "EnumValue_20260219_171613_466e2c82",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 11,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 2
}

--- REQUEST
DELETE /enumvalues/7
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enumvalues/8
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/11
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: enumvalues_item
================================================================================

================================================================================
GET/PUT/DELETE /enumvalues/<id>
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171613_e805423d",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 12,
  "message": "Enum created"
}

--- REQUEST
POST /enums/12/enumvalues
Payload:
{
  "enum_field_name": "EnumValue_20260219_171613_2caaddae",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 9,
  "message": "Enum value created"
}

--- REQUEST
GET /enumvalues/9
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enum_field_id": 9,
  "enum_field_name": "EnumValue_20260219_171613_2caaddae",
  "enum_field_note": "Demo enum value",
  "enum_field_value": "1",
  "enum_id": 12,
  "enum_log_value": "ENUM_ONE"
}
GET:
{
  "enum_field_id": 9,
  "enum_field_name": "EnumValue_20260219_171613_2caaddae",
  "enum_field_note": "Demo enum value",
  "enum_field_value": "1",
  "enum_id": 12,
  "enum_log_value": "ENUM_ONE"
}

--- REQUEST
PUT /enumvalues/9
Payload:
{
  "enum_field_name": "EnumValue_20260219_171613_2caaddae",
  "enum_field_value": "2",
  "enum_log_value": "ENUM_TWO",
  "enum_field_note": "Updated"
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Enum value updated"
}
PUT:
{
  "message": "Enum value updated"
}

--- REQUEST
GET /enumvalues/9
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enum_field_id": 9,
  "enum_field_name": "EnumValue_20260219_171613_2caaddae",
  "enum_field_note": "Updated",
  "enum_field_value": "2",
  "enum_id": 12,
  "enum_log_value": "ENUM_TWO"
}
GET after update:
{
  "enum_field_id": 9,
  "enum_field_name": "EnumValue_20260219_171613_2caaddae",
  "enum_field_note": "Updated",
  "enum_field_value": "2",
  "enum_id": 12,
  "enum_log_value": "ENUM_TWO"
}

--- REQUEST
DELETE /enumvalues/9
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/12
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /enumvalues/9
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Enum value not found"
}
After delete (verification):
{
  "error": "Enum value not found"
}

================================================================================
Demo: enumvalues_root
================================================================================

================================================================================
GET/POST /enumvalues
================================================================================

--- REQUEST
POST /enums
Payload:
{
  "enum_name": "Enum_20260219_171613_18e793cc",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 13,
  "message": "Enum created"
}

--- REQUEST
GET /enumvalues
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}
Before:
{
  "enumvalues": [],
  "number_of_enumvalues": 0
}

--- REQUEST
POST /enumvalues
Payload:
{
  "enum_field_name": "EnumValue_20260219_171613_8529b94e",
  "enum_field_value": "1",
  "enum_log_value": "ENUM_ONE",
  "enum_field_note": "Demo enum value",
  "enum_id": 13
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 10,
  "message": "Enum value created"
}
POST:
{
  "id": 10,
  "message": "Enum value created"
}

--- REQUEST
GET /enumvalues
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enumvalues": [
    {
      "enum_field_id": 10,
      "enum_field_name": "EnumValue_20260219_171613_8529b94e",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 13,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}
After (verification):
{
  "enumvalues": [
    {
      "enum_field_id": 10,
      "enum_field_name": "EnumValue_20260219_171613_8529b94e",
      "enum_field_note": "Demo enum value",
      "enum_field_value": "1",
      "enum_id": 13,
      "enum_log_value": "ENUM_ONE"
    }
  ],
  "number_of_enumvalues": 1
}

--- REQUEST
DELETE /enumvalues/10
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /enums/13
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: object_dependencies_root
================================================================================

================================================================================
POST /objects/<object_id>/dependencies
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_acb249cf",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 9,
  "message": "Object 'Object_20260219_171613_acb249cf' added successfully."
}

--- REQUEST
GET /objects/Object_20260219_171613_acb249cf
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [],
  "id": 9,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_acb249cf",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
Before:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [],
  "id": 9,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_acb249cf",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
POST /objects/9/dependencies
Payload:
{
  "name": "Dependency_20260219_171613_96114a77",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Object dependency added successfully."
}
POST payload:
{
  "name": "Dependency_20260219_171613_96114a77",
  "type": "uint",
  "size": 8
}

--- REQUEST
GET /objects/Object_20260219_171613_acb249cf
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [
    {
      "description": null,
      "endianness": null,
      "id": 2,
      "name": "Dependency_20260219_171613_96114a77",
      "notes": null,
      "object_id": 9,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": null,
      "type": "uint"
    }
  ],
  "endianness": "big",
  "fields": [],
  "id": 9,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_acb249cf",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
After (verification):
{
  "depends_on": [
    {
      "description": null,
      "endianness": null,
      "id": 2,
      "name": "Dependency_20260219_171613_96114a77",
      "notes": null,
      "object_id": 9,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": null,
      "type": "uint"
    }
  ],
  "endianness": "big",
  "fields": [],
  "id": 9,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_acb249cf",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
DELETE /objects/Object_20260219_171613_acb249cf
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: object_fields_bulk
================================================================================

================================================================================
POST /objects/<object_id>/fields/bulk
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_2a9315e1",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 10,
  "message": "Object 'Object_20260219_171613_2a9315e1' added successfully."
}

--- REQUEST
POST /objects/10/fields/bulk
Payload:
{
  "fields": [
    {
      "offset": 0,
      "name": "Field_20260219_171613_39d59016",
      "type": "uint",
      "size": 8
    },
    {
      "offset": 0,
      "name": "Field_20260219_171613_62b728e2",
      "type": "uint",
      "size": 8
    }
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "count": 2,
  "ids": [
    5,
    6
  ],
  "message": "Successfully imported 2 object fields"
}
POST:
{
  "count": 2,
  "ids": [
    5,
    6
  ],
  "message": "Successfully imported 2 object fields"
}

--- REQUEST
GET /objects/Object_20260219_171613_2a9315e1
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 5,
      "inputs": null,
      "name": "Field_20260219_171613_39d59016",
      "notes": null,
      "object_id": 10,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    },
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 6,
      "inputs": null,
      "name": "Field_20260219_171613_62b728e2",
      "notes": null,
      "object_id": 10,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    }
  ],
  "id": 10,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_2a9315e1",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
After (verification):
{
  "depends_on": [],
  "endianness": "big",
  "fields": [
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 5,
      "inputs": null,
      "name": "Field_20260219_171613_39d59016",
      "notes": null,
      "object_id": 10,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    },
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 6,
      "inputs": null,
      "name": "Field_20260219_171613_62b728e2",
      "notes": null,
      "object_id": 10,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    }
  ],
  "id": 10,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_2a9315e1",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
DELETE /object-fields/5
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /object-fields/6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_2a9315e1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: object_fields_item
================================================================================

================================================================================
PUT/DELETE /object-fields/<field_id>
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_cdd68187",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 11,
  "message": "Object 'Object_20260219_171613_cdd68187' added successfully."
}

--- REQUEST
POST /objects/11/fields
Payload:
{
  "offset": 0,
  "name": "Field_20260219_171613_652cedd8",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Object field added successfully."
}

--- REQUEST
PUT /object-fields/7
Payload:
{
  "offset": 0,
  "name": "UpdatedField",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Object field updated successfully."
}
PUT:
{
  "message": "Object field updated successfully."
}

--- REQUEST
GET /objects/Object_20260219_171613_cdd68187
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 7,
      "inputs": null,
      "name": "UpdatedField",
      "notes": null,
      "object_id": 11,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    }
  ],
  "id": 11,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_cdd68187",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
After (verification):
{
  "depends_on": [],
  "endianness": "big",
  "fields": [
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 7,
      "inputs": null,
      "name": "UpdatedField",
      "notes": null,
      "object_id": 11,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    }
  ],
  "id": 11,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_cdd68187",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
DELETE /object-fields/7
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_cdd68187
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: object_fields_root
================================================================================

================================================================================
POST /objects/<object_id>/fields
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_cacf6939",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 12,
  "message": "Object 'Object_20260219_171613_cacf6939' added successfully."
}

--- REQUEST
GET /objects/Object_20260219_171613_cacf6939
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [],
  "id": 12,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_cacf6939",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
Before:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [],
  "id": 12,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_cacf6939",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
POST /objects/12/fields
Payload:
{
  "offset": 0,
  "name": "Field_20260219_171613_7cc14983",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Object field added successfully."
}
POST payload:
{
  "offset": 0,
  "name": "Field_20260219_171613_7cc14983",
  "type": "uint",
  "size": 8
}

--- REQUEST
GET /objects/Object_20260219_171613_cacf6939
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 8,
      "inputs": null,
      "name": "Field_20260219_171613_7cc14983",
      "notes": null,
      "object_id": 12,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    }
  ],
  "id": 12,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_cacf6939",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
After (verification):
{
  "depends_on": [],
  "endianness": "big",
  "fields": [
    {
      "additional_inputs": null,
      "conditional_fields": [],
      "description": null,
      "element_type": null,
      "id": 8,
      "inputs": null,
      "name": "Field_20260219_171613_7cc14983",
      "notes": null,
      "object_id": 12,
      "offset": 0,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "type": "uint",
      "until_condition": null
    }
  ],
  "id": 12,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_cacf6939",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
DELETE /object-fields/8
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_cacf6939
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: object_switches_root
================================================================================

================================================================================
GET/POST /objects/<object_id>/switches
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_dfc92763",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 13,
  "message": "Object 'Object_20260219_171613_dfc92763' added successfully."
}

--- REQUEST
GET /objects/13/switches
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /objects/13/switches
Payload:
{
  "name": "Switch_20260219_171613_7f6eec5b",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Switch created"
}
POST payload:
{
  "name": "Switch_20260219_171613_7f6eec5b",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}

--- REQUEST
GET /objects/13/switches
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "default_action": {
      "description": null,
      "element_type": null,
      "id": 4,
      "name": "DefaultAction",
      "notes": null,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": 4,
      "type": "uint",
      "until_condition": null
    },
    "id": 4,
    "name": "Switch_20260219_171613_7f6eec5b",
    "until_condition": null
  }
]
After (verification):
[
  {
    "default_action": {
      "description": null,
      "element_type": null,
      "id": 4,
      "name": "DefaultAction",
      "notes": null,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": 4,
      "type": "uint",
      "until_condition": null
    },
    "id": 4,
    "name": "Switch_20260219_171613_7f6eec5b",
    "until_condition": null
  }
]

--- REQUEST
DELETE /switches/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_dfc92763
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: objects_download
================================================================================

================================================================================
GET /objects/download
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_52afeef2",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 14,
  "message": "Object 'Object_20260219_171613_52afeef2' added successfully."
}

--- REQUEST
GET /objects/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<289 bytes>
Status: 200
Bytes: 289

--- REQUEST
DELETE /objects/Object_20260219_171613_52afeef2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: objects_item
================================================================================

================================================================================
GET/PUT/DELETE /objects/<name>
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_9ecad41e",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 15,
  "message": "Object 'Object_20260219_171613_9ecad41e' added successfully."
}

--- REQUEST
GET /objects/Object_20260219_171613_9ecad41e
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [],
  "id": 15,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_9ecad41e",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}
GET:
{
  "depends_on": [],
  "endianness": "big",
  "fields": [],
  "id": 15,
  "log_independently": true,
  "log_with_parent": false,
  "name": "Object_20260219_171613_9ecad41e",
  "note": "Demo note",
  "reference": "Demo object",
  "scope": "general"
}

--- REQUEST
PUT /objects/Object_20260219_171613_9ecad41e
Payload:
{
  "name": "Object_20260219_171613_9ecad41e",
  "reference": "Updated",
  "note": "Updated",
  "log_independently": false,
  "log_with_parent": true,
  "endianness": "little",
  "scope": "general"
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Object 'Object_20260219_171613_9ecad41e' updated successfully."
}
PUT:
{
  "message": "Object 'Object_20260219_171613_9ecad41e' updated successfully."
}

--- REQUEST
GET /objects/Object_20260219_171613_9ecad41e
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "depends_on": [],
  "endianness": "little",
  "fields": [],
  "id": 15,
  "log_independently": false,
  "log_with_parent": true,
  "name": "Object_20260219_171613_9ecad41e",
  "note": "Updated",
  "reference": "Updated",
  "scope": "general"
}
GET after update:
{
  "depends_on": [],
  "endianness": "little",
  "fields": [],
  "id": 15,
  "log_independently": false,
  "log_with_parent": true,
  "name": "Object_20260219_171613_9ecad41e",
  "note": "Updated",
  "reference": "Updated",
  "scope": "general"
}

--- REQUEST
DELETE /objects/Object_20260219_171613_9ecad41e
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /objects/Object_20260219_171613_9ecad41e
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Object not found"
}
After delete (verification):
{
  "error": "Object not found"
}

================================================================================
Demo: objects_root
================================================================================

================================================================================
GET/POST /objects
================================================================================

--- REQUEST
GET /objects
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_a91e8143",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 16,
  "message": "Object 'Object_20260219_171613_a91e8143' added successfully."
}
POST payload:
{
  "name": "Object_20260219_171613_a91e8143",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}

--- REQUEST
GET /objects
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  "Object_20260219_171613_a91e8143"
]
After (verification):
[
  "Object_20260219_171613_a91e8143"
]

--- REQUEST
DELETE /objects/Object_20260219_171613_a91e8143
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: parsers_configuration
================================================================================

================================================================================
GET/POST /parsers/<parser_name>/configuration
================================================================================

--- REQUEST
POST /parsers
Payload:
{
  "parser_name": "Parser_20260219_171613_58205d6c"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Parser created"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_58205d6c/configuration
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Parser has no configuration"
}
Before:
{
  "error": "Parser has no configuration"
}

--- REQUEST
POST /parsers/Parser_20260219_171613_58205d6c/configuration
Payload:
{
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 25,
  "message": "Configuration created"
}
POST:
{
  "id": 25,
  "message": "Configuration created"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_58205d6c/configuration
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "conversion_file": null,
  "copyright": [],
  "entry_point": "parse_demo",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "id": 25,
  "long_description": "",
  "parser_name": "Parser_20260219_171613_58205d6c",
  "port_tuples": [],
  "scope": [],
  "short_description": "",
  "signature_file": null,
  "user_types": [],
  "uses_layer_2": false,
  "uses_tcp_ip": true,
  "uses_udp": false
}
After (verification):
{
  "conversion_file": null,
  "copyright": [],
  "entry_point": "parse_demo",
  "ethernet_protocol_number": null,
  "gitignore": null,
  "id": 25,
  "long_description": "",
  "parser_name": "Parser_20260219_171613_58205d6c",
  "port_tuples": [],
  "scope": [],
  "short_description": "",
  "signature_file": null,
  "user_types": [],
  "uses_layer_2": false,
  "uses_tcp_ip": true,
  "uses_udp": false
}

--- REQUEST
DELETE /parsers/Parser_20260219_171613_58205d6c
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Parser_20260219_171613_58205d6c
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /parsers/Parser_20260219_171613_58205d6c/configuration
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Parser not found"
}
After cleanup (verification):
{
  "error": "Parser not found"
}

================================================================================
Demo: parsers_enums
================================================================================

================================================================================
GET/POST /parsers/<parser_name>/enums
================================================================================

--- REQUEST
POST /parsers
Payload:
{
  "parser_name": "Parser_20260219_171613_e6278d55"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Parser created"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_e6278d55/enums
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [],
  "number_of_enums": 0
}
Before:
{
  "enums": [],
  "number_of_enums": 0
}

--- REQUEST
POST /parsers/Parser_20260219_171613_e6278d55/enums
Payload:
{
  "enum_name": "Enum_20260219_171613_e1e608b8",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 14,
  "message": "Enum created"
}
POST payload:
{
  "enum_name": "Enum_20260219_171613_e1e608b8",
  "enum_reference": "Demo reference",
  "enum_notes": "Demo notes",
  "enum_size": 8,
  "enum_endianness": "little"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_e6278d55/enums
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 14,
      "enum_name": "Enum_20260219_171613_e1e608b8",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "parser_id": 7
    }
  ],
  "number_of_enums": 1
}
After (verification):
{
  "enums": [
    {
      "enum_endianness": "little",
      "enum_id": 14,
      "enum_name": "Enum_20260219_171613_e1e608b8",
      "enum_notes": "Demo notes",
      "enum_reference": "Demo reference",
      "enum_size": 8,
      "parser_id": 7
    }
  ],
  "number_of_enums": 1
}

--- REQUEST
DELETE /enums/14
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /parsers/Parser_20260219_171613_e6278d55
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: parsers_item
================================================================================

================================================================================
GET/PUT/DELETE /parsers/<parser_name>
================================================================================

--- REQUEST
POST /parsers
Payload:
{
  "parser_name": "Parser_20260219_171613_7e3b9888"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Parser created"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_7e3b9888
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "configuration_id": null,
  "id": 8,
  "parser_name": "Parser_20260219_171613_7e3b9888"
}
GET:
{
  "configuration_id": null,
  "id": 8,
  "parser_name": "Parser_20260219_171613_7e3b9888"
}

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171613_a8e68a9c",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 26,
  "message": "Configuration 'Config_20260219_171613_a8e68a9c' created successfully."
}

--- REQUEST
PUT /parsers/Parser_20260219_171613_7e3b9888
Payload:
{
  "configuration_id": 26
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Parser updated"
}
PUT:
{
  "message": "Parser updated"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_7e3b9888
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "configuration_id": 26,
  "id": 8,
  "parser_name": "Parser_20260219_171613_7e3b9888"
}
GET after update:
{
  "configuration_id": 26,
  "id": 8,
  "parser_name": "Parser_20260219_171613_7e3b9888"
}

--- REQUEST
DELETE /parsers/Parser_20260219_171613_7e3b9888
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /configurations/Config_20260219_171613_a8e68a9c
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /parsers/Parser_20260219_171613_7e3b9888
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Parser not found"
}
After delete (verification):
{
  "error": "Parser not found"
}

================================================================================
Demo: parsers_root
================================================================================

================================================================================
GET/POST /parsers
================================================================================

--- REQUEST
GET /parsers
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_parsers": 0,
  "parsers": []
}
Before:
{
  "number_of_parsers": 0,
  "parsers": []
}

--- REQUEST
POST /parsers
Payload:
{
  "parser_name": "Parser_20260219_171613_defec8a3"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 9,
  "message": "Parser created"
}

--- REQUEST
GET /parsers/Parser_20260219_171613_defec8a3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "configuration_id": null,
  "id": 9,
  "parser_name": "Parser_20260219_171613_defec8a3"
}
Created:
{
  "configuration_id": null,
  "id": 9,
  "parser_name": "Parser_20260219_171613_defec8a3"
}

--- REQUEST
GET /parsers
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_parsers": 1,
  "parsers": [
    {
      "configuration_id": null,
      "id": 9,
      "parser_name": "Parser_20260219_171613_defec8a3"
    }
  ]
}
After (verification):
{
  "number_of_parsers": 1,
  "parsers": [
    {
      "configuration_id": null,
      "id": 9,
      "parser_name": "Parser_20260219_171613_defec8a3"
    }
  ]
}

--- REQUEST
DELETE /parsers/Parser_20260219_171613_defec8a3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /parsers
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_parsers": 0,
  "parsers": []
}
After cleanup (verification):
{
  "number_of_parsers": 0,
  "parsers": []
}

================================================================================
Demo: port_tuple_root
================================================================================

================================================================================
GET/POST /port_tuple
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171613_3404e1fe",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 27,
  "message": "Configuration 'Config_20260219_171613_3404e1fe' created successfully."
}

--- REQUEST
GET /port_tuple
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_port_tuples": 0,
  "port_tuples": []
}
Before:
{
  "number_of_port_tuples": 0,
  "port_tuples": []
}

--- REQUEST
POST /port_tuple
Payload:
{
  "protocol": "tcp",
  "port": 443,
  "configuration_id": 27
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Port tuple created"
}
POST payload:
{
  "protocol": "tcp",
  "port": 443,
  "configuration_id": 27
}

--- REQUEST
GET /port_tuple
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_port_tuples": 1,
  "port_tuples": [
    {
      "id": 2,
      "port": 443,
      "protocol": "tcp"
    }
  ]
}
After (verification):
{
  "number_of_port_tuples": 1,
  "port_tuples": [
    {
      "id": 2,
      "port": 443,
      "protocol": "tcp"
    }
  ]
}

--- REQUEST
DELETE /configurations/Config_20260219_171613_3404e1fe
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: porttuples_item
================================================================================

================================================================================
GET/PUT/DELETE /porttuples/<id>
================================================================================

--- REQUEST
POST /porttuples
Payload:
{
  "protocol": "udp",
  "port": 53
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "PortTuple 'udp' added successfully."
}

--- REQUEST
GET /porttuples/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "id": 3,
  "port": 53,
  "protocol": "udp"
}
GET:
{
  "id": 3,
  "port": 53,
  "protocol": "udp"
}

--- REQUEST
PUT /porttuples/3
Payload:
{
  "protocol": "tcp",
  "port": 8443
}
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)
PUT:
No content (204)

--- REQUEST
GET /porttuples/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "id": 3,
  "port": 8443,
  "protocol": "tcp"
}
GET after update:
{
  "id": 3,
  "port": 8443,
  "protocol": "tcp"
}

--- REQUEST
DELETE /porttuples/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /porttuples/3
--- RESPONSE
Status: 404
Content-Type: text/html; charset=utf-8
Body:
<!doctype html>
<html lang=en>
<title>404 Not Found</title>
<h1>Not Found</h1>
<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>

After delete (verification):
<!doctype html>
<html lang=en>
<title>404 Not Found</title>
<h1>Not Found</h1>
<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>


================================================================================
Demo: porttuples_root
================================================================================

================================================================================
GET/POST /porttuples
================================================================================

--- REQUEST
GET /porttuples
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /porttuples
Payload:
{
  "protocol": "udp",
  "port": 53
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "PortTuple 'udp' added successfully."
}
POST payload:
{
  "protocol": "udp",
  "port": 53
}

--- REQUEST
GET /porttuples
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "id": 4,
    "port": 53,
    "protocol": "udp"
  }
]
After (verification):
[
  {
    "id": 4,
    "port": 53,
    "protocol": "udp"
  }
]

--- REQUEST
DELETE /porttuples/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: root_export_data
================================================================================

================================================================================
GET /export_data
================================================================================

--- REQUEST
GET /export_data
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "enums": [],
  "bitfields": [],
  "objects": [],
  "direct_fields": [],
  "usertypes": [],
  "switches": [],
  "offsets": []
}
Status: 200
Content-Type: application/json
Bytes: 144

================================================================================
Demo: root_health
================================================================================

================================================================================
GET /health
================================================================================

--- REQUEST
GET /health
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "status": "ok"
}
Response:
{
  "status": "ok"
}

================================================================================
Demo: root_index
================================================================================

================================================================================
GET /
================================================================================

--- REQUEST
GET /
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Parsnip Parser Backend API",
  "try": [
    "/configurations",
    "/enums",
    "/bitfields",
    "/objects",
    "/switches"
  ]
}
Response:
{
  "message": "Parsnip Parser Backend API",
  "try": [
    "/configurations",
    "/enums",
    "/bitfields",
    "/objects",
    "/switches"
  ]
}

================================================================================
Demo: scopes_root
================================================================================

================================================================================
GET/POST /scopes
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171613_d6a65775",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 28,
  "message": "Configuration 'Config_20260219_171613_d6a65775' created successfully."
}

--- REQUEST
GET /scopes
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_scopes": 0,
  "scopes": []
}
Before:
{
  "number_of_scopes": 0,
  "scopes": []
}

--- REQUEST
POST /scopes
Payload:
{
  "name": "Scope_20260219_171613_c0211a12",
  "configuration_id": 28
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Scope created"
}
POST payload:
{
  "name": "Scope_20260219_171613_c0211a12",
  "configuration_id": 28
}

--- REQUEST
GET /scopes
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_scopes": 1,
  "scopes": [
    {
      "id": 2,
      "name": "Scope_20260219_171613_c0211a12"
    }
  ]
}
After (verification):
{
  "number_of_scopes": 1,
  "scopes": [
    {
      "id": 2,
      "name": "Scope_20260219_171613_c0211a12"
    }
  ]
}

--- REQUEST
DELETE /configurations/Config_20260219_171613_d6a65775
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: switch_dependencies_item
================================================================================

================================================================================
DELETE /switch-dependencies/<dep_id>
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_76b495d1",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 17,
  "message": "Object 'Object_20260219_171613_76b495d1' added successfully."
}

--- REQUEST
POST /objects/17/switches
Payload:
{
  "name": "Switch_20260219_171613_2b7980c4",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 5,
  "message": "Switch created"
}

--- REQUEST
POST /switches/5/dependencies
Payload:
{
  "name": "SwitchDep_20260219_171613_2f6a44a8",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Switch dependency added"
}

--- REQUEST
DELETE /switch-dependencies/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /switches/5/dependencies
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
After delete (verification):
[]

--- REQUEST
DELETE /switches/5
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_76b495d1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: switch_dependencies_root
================================================================================

================================================================================
GET/POST /switches/<switch_id>/dependencies
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_b60bae22",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 18,
  "message": "Object 'Object_20260219_171613_b60bae22' added successfully."
}

--- REQUEST
POST /objects/18/switches
Payload:
{
  "name": "Switch_20260219_171613_a5690d62",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 6,
  "message": "Switch created"
}

--- REQUEST
GET /switches/6/dependencies
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /switches/6/dependencies
Payload:
{
  "name": "SwitchDep_20260219_171613_d0c6eb3d",
  "type": "uint",
  "size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "Switch dependency added"
}
POST payload:
{
  "name": "SwitchDep_20260219_171613_d0c6eb3d",
  "type": "uint",
  "size": 8
}

--- REQUEST
GET /switches/6/dependencies
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "id": 4,
    "name": "SwitchDep_20260219_171613_d0c6eb3d",
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint"
  }
]
After (verification):
[
  {
    "id": 4,
    "name": "SwitchDep_20260219_171613_d0c6eb3d",
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint"
  }
]

--- REQUEST
DELETE /switch-dependencies/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /switches/6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_b60bae22
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: switch_options_item
================================================================================

================================================================================
DELETE /switch-options/<option_id>
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_91288ae4",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 19,
  "message": "Object 'Object_20260219_171613_91288ae4' added successfully."
}

--- REQUEST
POST /objects/19/switches
Payload:
{
  "name": "Switch_20260219_171613_533c6ac5",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 7,
  "message": "Switch created"
}

--- REQUEST
POST /switches/7/options
Payload:
{
  "value": "1",
  "action_name": "OptionAction",
  "action_type": "uint",
  "action_size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "Switch option added"
}

--- REQUEST
DELETE /switch-options/2
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /switches/7/options
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
After delete (verification):
[]

--- REQUEST
DELETE /switches/7
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_91288ae4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: switch_options_root
================================================================================

================================================================================
GET/POST /switches/<switch_id>/options
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_17b9f1f6",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 20,
  "message": "Object 'Object_20260219_171613_17b9f1f6' added successfully."
}

--- REQUEST
POST /objects/20/switches
Payload:
{
  "name": "Switch_20260219_171613_d6ba8d16",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 8,
  "message": "Switch created"
}

--- REQUEST
GET /switches/8/options
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /switches/8/options
Payload:
{
  "value": "1",
  "action_name": "OptionAction",
  "action_type": "uint",
  "action_size": 8
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "Switch option added"
}
POST payload:
{
  "value": "1",
  "action_name": "OptionAction",
  "action_type": "uint",
  "action_size": 8
}

--- REQUEST
GET /switches/8/options
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "action_description": null,
    "action_name": "OptionAction",
    "action_notes": null,
    "action_size": 8,
    "action_type": "uint",
    "element_type": null,
    "id": 3,
    "reference_scope": null,
    "reference_type": null,
    "until_condition": null,
    "value": "1"
  }
]
After (verification):
[
  {
    "action_description": null,
    "action_name": "OptionAction",
    "action_notes": null,
    "action_size": 8,
    "action_type": "uint",
    "element_type": null,
    "id": 3,
    "reference_scope": null,
    "reference_type": null,
    "until_condition": null,
    "value": "1"
  }
]

--- REQUEST
DELETE /switch-options/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /switches/8
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_17b9f1f6
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: switches_download
================================================================================

================================================================================
GET /switches/download
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_91865de1",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 21,
  "message": "Object 'Object_20260219_171613_91865de1' added successfully."
}

--- REQUEST
POST /objects/21/switches
Payload:
{
  "name": "Switch_20260219_171613_c12f4e69",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 9,
  "message": "Switch created"
}

--- REQUEST
GET /switches/download
--- RESPONSE
Status: 200
Content-Type: application/zip
Body:
<321 bytes>
Status: 200
Bytes: 321

--- REQUEST
DELETE /switches/9
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_91865de1
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: switches_item
================================================================================

================================================================================
GET/PUT/DELETE /switches/<switch_id>
================================================================================

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_9280540f",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 22,
  "message": "Object 'Object_20260219_171613_9280540f' added successfully."
}

--- REQUEST
POST /objects/22/switches
Payload:
{
  "name": "Switch_20260219_171613_2eb57b33",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 10,
  "message": "Switch created"
}

--- REQUEST
GET /switches/10
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "default_action": {
    "description": null,
    "element_type": null,
    "name": "DefaultAction",
    "notes": null,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  },
  "id": 10,
  "name": "Switch_20260219_171613_2eb57b33",
  "object_id": 22,
  "until_condition": null
}
GET:
{
  "default_action": {
    "description": null,
    "element_type": null,
    "name": "DefaultAction",
    "notes": null,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  },
  "id": 10,
  "name": "Switch_20260219_171613_2eb57b33",
  "object_id": 22,
  "until_condition": null
}

--- REQUEST
PUT /switches/10
Payload:
{
  "name": "UpdatedSwitch"
}
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "message": "Switch updated"
}
PUT:
{
  "message": "Switch updated"
}

--- REQUEST
GET /switches/10
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "default_action": {
    "description": null,
    "element_type": null,
    "name": "DefaultAction",
    "notes": null,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  },
  "id": 10,
  "name": "UpdatedSwitch",
  "object_id": 22,
  "until_condition": null
}
GET after update:
{
  "default_action": {
    "description": null,
    "element_type": null,
    "name": "DefaultAction",
    "notes": null,
    "reference_scope": null,
    "reference_type": null,
    "size": 8,
    "type": "uint",
    "until_condition": null
  },
  "id": 10,
  "name": "UpdatedSwitch",
  "object_id": 22,
  "until_condition": null
}

--- REQUEST
DELETE /switches/10
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_9280540f
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /switches/10
--- RESPONSE
Status: 404
Content-Type: application/json
Body:
{
  "error": "Switch not found"
}
After delete (verification):
{
  "error": "Switch not found"
}

================================================================================
Demo: switches_root
================================================================================

================================================================================
GET /switches
================================================================================

--- REQUEST
GET /switches
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /objects
Payload:
{
  "name": "Object_20260219_171613_8deceb4b",
  "reference": "Demo object",
  "note": "Demo note",
  "log_independently": true,
  "log_with_parent": false,
  "endianness": "big",
  "scope": "general"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 23,
  "message": "Object 'Object_20260219_171613_8deceb4b' added successfully."
}

--- REQUEST
POST /objects/23/switches
Payload:
{
  "name": "Switch_20260219_171613_de769194",
  "until_condition": null,
  "default_action": {
    "type": "uint",
    "name": "DefaultAction",
    "size": 8
  }
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 11,
  "message": "Switch created"
}

--- REQUEST
GET /switches
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "configuration_id": null,
    "default_action": {
      "description": null,
      "element_type": null,
      "id": 11,
      "name": "DefaultAction",
      "notes": null,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": 11,
      "type": "uint",
      "until_condition": null
    },
    "dependencies": [],
    "id": 11,
    "name": "Switch_20260219_171613_de769194",
    "object_id": 23,
    "options": [],
    "until_condition": null
  }
]
After (verification):
[
  {
    "configuration_id": null,
    "default_action": {
      "description": null,
      "element_type": null,
      "id": 11,
      "name": "DefaultAction",
      "notes": null,
      "reference_scope": null,
      "reference_type": null,
      "size": 8,
      "switch_id": 11,
      "type": "uint",
      "until_condition": null
    },
    "dependencies": [],
    "id": 11,
    "name": "Switch_20260219_171613_de769194",
    "object_id": 23,
    "options": [],
    "until_condition": null
  }
]

--- REQUEST
DELETE /switches/11
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
DELETE /objects/Object_20260219_171613_8deceb4b
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: user_types_root
================================================================================

================================================================================
GET/POST /user_types
================================================================================

--- REQUEST
POST /configurations
Payload:
{
  "parser_name": "Config_20260219_171613_4a771c84",
  "entry_point": "parse_demo",
  "uses_tcp_ip": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "scope": [
    "general"
  ]
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 29,
  "message": "Configuration 'Config_20260219_171613_4a771c84' created successfully."
}

--- REQUEST
GET /user_types
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_user_types": 0,
  "user_types": []
}
Before:
{
  "number_of_user_types": 0,
  "user_types": []
}

--- REQUEST
POST /user_types
Payload:
{
  "type_name": "UserType_20260219_171613_285337d0",
  "func_name": "fn",
  "return_type": "uint",
  "configuration_id": 29
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 2,
  "message": "User type created"
}
POST payload:
{
  "type_name": "UserType_20260219_171613_285337d0",
  "func_name": "fn",
  "return_type": "uint",
  "configuration_id": 29
}

--- REQUEST
GET /user_types
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "number_of_user_types": 1,
  "user_types": [
    {
      "id": 2,
      "return_type": "uint",
      "type_name": "UserType_20260219_171613_285337d0"
    }
  ]
}
After (verification):
{
  "number_of_user_types": 1,
  "user_types": [
    {
      "id": 2,
      "return_type": "uint",
      "type_name": "UserType_20260219_171613_285337d0"
    }
  ]
}

--- REQUEST
DELETE /configurations/Config_20260219_171613_4a771c84
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

================================================================================
Demo: usertypes_item
================================================================================

================================================================================
GET/PUT/DELETE /usertypes/<id>
================================================================================

--- REQUEST
POST /usertypes
Payload:
{
  "type_name": "LegacyType_20260219_171613_1235a080",
  "func_name": "legacy_fn",
  "return_type": "uint"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 3,
  "message": "UserType 'LegacyType_20260219_171613_1235a080' added successfully."
}

--- REQUEST
GET /usertypes/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "id": 3,
  "return_type": "uint",
  "type_name": "LegacyType_20260219_171613_1235a080"
}
GET:
{
  "id": 3,
  "return_type": "uint",
  "type_name": "LegacyType_20260219_171613_1235a080"
}

--- REQUEST
PUT /usertypes/3
Payload:
{
  "type_name": "UpdatedType",
  "func_name": "updated_fn",
  "return_type": "uint"
}
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)
PUT:
No content (204)

--- REQUEST
GET /usertypes/3
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
{
  "id": 3,
  "return_type": "uint",
  "type_name": "UpdatedType"
}
GET after update:
{
  "id": 3,
  "return_type": "uint",
  "type_name": "UpdatedType"
}

--- REQUEST
DELETE /usertypes/3
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

--- REQUEST
GET /usertypes/3
--- RESPONSE
Status: 404
Content-Type: text/html; charset=utf-8
Body:
<!doctype html>
<html lang=en>
<title>404 Not Found</title>
<h1>Not Found</h1>
<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>

After delete (verification):
<!doctype html>
<html lang=en>
<title>404 Not Found</title>
<h1>Not Found</h1>
<p>The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.</p>


================================================================================
Demo: usertypes_root
================================================================================

================================================================================
GET/POST /usertypes
================================================================================

--- REQUEST
GET /usertypes
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[]
Before:
[]

--- REQUEST
POST /usertypes
Payload:
{
  "type_name": "LegacyType_20260219_171613_64af2f03",
  "func_name": "legacy_fn",
  "return_type": "uint"
}
--- RESPONSE
Status: 201
Content-Type: application/json
Body:
{
  "id": 4,
  "message": "UserType 'LegacyType_20260219_171613_64af2f03' added successfully."
}
POST payload:
{
  "type_name": "LegacyType_20260219_171613_64af2f03",
  "func_name": "legacy_fn",
  "return_type": "uint"
}

--- REQUEST
GET /usertypes
--- RESPONSE
Status: 200
Content-Type: application/json
Body:
[
  {
    "id": 4,
    "return_type": "uint",
    "type_name": "LegacyType_20260219_171613_64af2f03"
  }
]
After (verification):
[
  {
    "id": 4,
    "return_type": "uint",
    "type_name": "LegacyType_20260219_171613_64af2f03"
  }
]

--- REQUEST
DELETE /usertypes/4
--- RESPONSE
Status: 204
Content-Type: text/html; charset=utf-8
Body: (empty)

All demo endpoints completed successfully.
