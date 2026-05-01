from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

VALID_FIELD_TYPES = {"uint", "int", "bool", "void", "bytes", "addr", "float", "enum", "object", "bitfield", "switch", "list"}
COMPLEX_TYPES = {'enum', 'object', 'bitfield'}
VALID_UINT_SIZES = [8, 16, 24, 32, 64]
VALID_ADDR_SIZES = [32, 64, 128]
VALID_ENDIANNESS = ['big', 'little']
PARSNIP_VERSION = "1.0"