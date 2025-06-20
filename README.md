# Configuration Management API

## Table of Contents
1. [Requirements](#requirements)
2. [Installation](#installation)
3. [Usage](#usage)
4. [Docker Instructions](#docker-instructions)
5. [API Endpoints](#api-endpoints)
6. [Class Structure](#class-structure)
7. [Examples](#examples)

## Requirements
- Python 3.8+
- Flask 2.0+
- Flask-SQLAlchemy
- PostgreSQL
- Additional dependencies listed in `requirements.txt`

## Installation
1. **Clone the repository:**
    ```sh
    git clone https://gitlab.com/yourusername/yourrepository.git
    cd yourrepository
    ```

2. **Create and activate a virtual environment:**
    ```sh
    python3 -m venv venv
    source venv/bin/activate
    ```

3. **Install the dependencies:**
    ```sh
    pip install -r requirements.txt
    ```

## Usage
1. **Set up the PostgreSQL database:**
   - Ensure you have a PostgreSQL database running and update the database URI in `app.py`.
   - Example URI: `postgresql://user:password@db/mydb`

2. **Initialize the database:**
   - Run the application to create the required tables automatically:
    ```sh
    python app.py
    ```

3. **Run the API server:**
    ```sh
    flask run
    ```

## Docker Instructions
To run the application using Docker Compose, follow these general steps:

1. **Create a `docker-compose.yml` file** in the root directory of your project. Here’s an example structure:
    ```yaml
    version: '3'
    services:
      app:
        build: .
        ports:
          - "5000:5000"
        environment:
          - DATABASE_URI=postgresql://user:password@db/mydb
        depends_on:
          - db

      db:
        image: postgres
        restart: always
        environment:
          POSTGRES_USER: user
          POSTGRES_PASSWORD: password
          POSTGRES_DB: mydb
    ```

2. **Build the Docker images and start the containers:**
    ```sh
    docker-compose up --build
    ```

3. **Access the API:**
   - Open your browser or API client and navigate to `http://localhost:5000`.

## API Endpoints
### Configuration Routes
- **GET /configurations/<string:parser_name>**
  - Retrieves a configuration by parser name. If not found, creates a default one.
  
- **PUT /configurations/<string:parser_name>**
  - Updates an existing configuration.

### UserType Routes
- **GET /usertypes**
  - Retrieves all user types.
  
- **GET /usertypes/<int:id>**
  - Retrieves a specific user type by ID.

- **POST /usertypes**
  - Creates a new user type.

- **PUT /usertypes/<int:id>**
  - Updates an existing user type.

- **DELETE /usertypes/<int:id>**
  - Deletes a user type by ID.

### Enum Routes
- **GET /enums**
  - Retrieves all enums.
  
- **GET /enums/<int:id>**
  - Retrieves a specific enum by ID.

- **POST /enums**
  - Creates a new enum.

- **PUT /enums/<int:id>**
  - Updates an existing enum.

- **DELETE /enums/<int:id>**
  - Deletes an enum by ID.

### Bitfield Routes
- **GET /bitfields**
  - Retrieves all bitfields.
  
- **GET /bitfields/<int:id>**
  - Retrieves a specific bitfield by ID.

- **POST /bitfields**
  - Creates a new bitfield.

- **PUT /bitfields/<int:id>**
  - Updates an existing bitfield.

- **DELETE /bitfields/<int:id>**
  - Deletes a bitfield by ID.

### Object and Switch Routes
- **GET /objects**
  - Retrieves all objects.
  
- **GET /objects/<string:name>**
  - Retrieves a specific object by name.

- **POST /objects**
  - Creates a new object.

- **DELETE /objects/<string:name>**
  - Deletes an object by name.

- **PUT /objects/<string:name>**
  - Updates an object by name.

- **GET /switches/<int:switch_id>**
  - Retrieves a specific switch by ID.

- **POST /objects/<int:object_id>/switches**
  - Creates a switch for a given object.

- **PUT /switches/<int:switch_id>**
  - Updates a switch.

- **DELETE /switches/<int:switch_id>**
  - Deletes a switch.

## Class Structure

### 1. Configuration
- **Purpose:** Represents configuration settings for a parser.
- **Attributes:**
  - `id`: Unique identifier.
  - `parser_name`: Name of the parser (unique).
  - `entry_point`: Entry point of the parser.
  - `uses_tcp_ip`: Boolean indicating if TCP/IP is used.
  - `uses_layer_2`: Boolean indicating if Layer 2 is used.
  - `ethernet_protocol_number`: Ethernet protocol number.
  - `port_tuples`: List of port tuples.
  - `scope`: List indicating the scope of the configuration.
- **Methods:**
  - `as_dict()`: Converts the instance to a dictionary for JSON serialization.

### 2. UserType
- **Purpose:** Represents user-defined types for configurations.
- **Attributes:**
  - `id`: Unique identifier.
  - `type_name`: Name of the user type.
  - `func_name`: Associated function name.
  - `return_type`: Return type of the function.
  - `configuration_id`: Foreign key linking to a configuration.
- **Relationships:**
  - `configuration`: Defines a relationship to the Configuration model.

### 3. Bitfield
- **Purpose:** Represents a bitfield structure.
- **Attributes:**
  - `id`: Unique identifier.
  - `bitfield_name`: Name of the bitfield.
  - `bitfield_reference`: Reference information.
  - `bitfield_note`: Additional notes.
  - `bitfield_size`: Size of the bitfield.
  - `endianness`: Endianness (big/little).
- **Relationships:**
  - `fields`: Defines one-to-many relationship with `BitfieldField`.

### 4. BitfieldField
- **Purpose:** Represents fields within a bitfield.
- **Attributes:**
  - `id`: Unique identifier.
  - `bitfield_id`: Foreign key linking to a Bitfield.
  - `field_name`: Name of the field.
  - `field_description`: Description of the field.
  - `field_note`: Additional notes.
  - `field_type`: Type of the field.
  - `reference_type`: Reference type for the field.
  - `starting_bit`: Starting bit position.
  - `ending_bit`: Ending bit position.

### 5. Enum
- **Purpose:** Represents an enumeration type.
- **Attributes:**
  - `id`: Unique identifier.
  - `name`: Name of the enum (unique).
  - `reference`: Reference information.
  - `note`: Additional notes.
  - `size`: Size of the enum.
- **Relationships:**
  - `values`: Defines one-to-many relationship with `EnumValue`.

### 6. EnumValue
- **Purpose:** Represents values within an enum.
- **Attributes:**
  - `id`: Unique identifier.
  - `enum_id`: Foreign key linking to an Enum.
  - `field_name`: Name of the field.
  - `field_value`: Value of the field.
  - `log_value`: Log representation of the value.
  - `field_note`: Additional notes.

### 7. Object
- **Purpose:** Represents an object with various properties.
- **Attributes:**
  - `id`: Unique identifier.
  - `name`: Name of the object (unique).
  - `reference`: Reference information.
  - `note`: Additional notes.
  - `log_independently`: Flag for independent logging.
  - `log_with_parent`: Flag for parent logging.
  - `endianness`: Endianness (if applicable).
  - `scope`: Defines the scope of the object.
- **Relationships:**
  - `depends_on`: Defines one-to-many relationship with `ObjectDependency`.
  - `fields`: Defines one-to-many relationship with `ObjectField`.

### 8. Switch
- **Purpose:** Represents a switch associated with an object.
- **Attributes:**
  - `id`: Unique identifier.
  - `name`: Name of the switch.
  - `object_id`: Foreign key linking to an Object.
  - `default_action`: Relationship for default actions.
  - `until_condition`: Condition for switch execution.
- **Relationships:**
  - `dependencies`: Defines one-to-many relationship with `SwitchDependency`.
  - `options`: Defines one-to-many relationship with `SwitchOption`.
  
 ### 9. ObjectField
- **Purpose:** Represents fields associated with an object.
- **Attributes:**
  - `id`: Unique identifier.
  - `object_id`: Foreign key linking to an Object.
  - `offset`: Offset position within the object.
  - `name`: Name of the field.
  - `description`: Description of the field.
  - `type`: Data type of the field (e.g., enum, object, bitfield, switch).
  - `size`: Size of the field.
  - `notes`: Additional notes regarding the field.
  - `reference_type`: Type of reference related to the field.
  - `element_type`: Specifies the element type (if applicable).
  - `reference_scope`: Scope of the reference.
  - `inputs`: JSON object for various input parameters.
  - `additional_inputs`: JSON object for additional input parameters.
  - `conditional_fields`: JSON object for conditional fields.
  - `until_condition`: JSON object defining conditions for operation.

### 10. SwitchDependency
- **Purpose:** Represents dependencies for a switch.
- **Attributes:**
  - `id`: Unique identifier.
  - `switch_id`: Foreign key linking to a Switch.
  - `name`: Name of the dependency.
  - `type`: Type of the dependency (e.g., valid type or enum).
  - `size`: Size of the dependency (optional).
  - `reference_type`: Type of reference for the dependency.
  - `reference_scope`: Scope of the reference.

### 11. SwitchOption
- **Purpose:** Represents options available for a switch.
- **Attributes:**
  - `id`: Unique identifier.
  - `switch_id`: Foreign key linking to a Switch.
  - `value`: Value associated with the option (must match type of dependency).
  - `action_name`: Name of the action to perform.
  - `action_description`: Description of the action.
  - `action_type`: Type of action (valid type, enum, or bitfield).
  - `action_size`: Size of the action (optional).
  - `action_notes`: Additional notes regarding the action.
  - `reference_type`: Type of reference associated with the action.
  - `element_type`: Specifies the element type (if applicable).
  - `reference_scope`: Scope of the reference.
  - `until_condition`: JSON object defining conditions for the option.

### 12. SwitchDefaultAction
- **Purpose:** Represents the default action for a switch.
- **Attributes:**
  - `id`: Unique identifier.
  - `switch_id`: Foreign key linking to a Switch.
  - `type`: Type of the default action (valid type or enum/bitfield/object).
  - `name`: Name of the default action.
  - `description`: Description of the action.
  - `size`: Size of the action (optional).
  - `notes`: Additional notes regarding the action.
  - `reference_type`: Type of reference associated with the action.
  - `element_type`: Specifies the element type (if applicable).
  - `reference_scope`: Scope of the reference.
  - `until_condition`: JSON object defining conditions for the action.

## Examples
### Retrieve a configuration
```sh
curl -X GET http://localhost:5000/configurations/my_parser
