* * * * *

Flask API with PostgreSQL Integration
=====================================

This project provides a Flask-based API integrated with PostgreSQL to manage different data structures like Enums, Bitfields, Objects, Protoports, and UserTypes. The application also includes functionality for exporting data and handling CRUD operations through RESTful routes.

Table of Contents
-----------------

-   [Project Overview](https://chatgpt.com/#project-overview)
-   [Technologies Used](https://chatgpt.com/#technologies-used)
-   [Installation & Setup](https://chatgpt.com/#installation-setup)
    -   [1\. Clone the repository](https://chatgpt.com/#1-clone-the-repository)
    -   [2\. Build and Run the Application with Docker](https://chatgpt.com/#2-build-and-run-the-application-with-docker)
    -   [3\. Configure Database](https://chatgpt.com/#3-configure-database)
-   [API Endpoints](https://chatgpt.com/#api-endpoints)
    -   [Enums Routes](https://chatgpt.com/#enums-routes)
    -   [Bitfields Routes](https://chatgpt.com/#bitfields-routes)
    -   [Objects Routes](https://chatgpt.com/#objects-routes)
    -   [Protoports Routes](https://chatgpt.com/#protoports-routes)
    -   [UserTypes Routes](https://chatgpt.com/#usertypes-routes)
    -   [Export Data Route](https://chatgpt.com/#export-data-route)
-   [Testing the API](https://chatgpt.com/#testing-the-api)
-   [Contributing](https://chatgpt.com/#contributing)

Project Overview
----------------

This project is a Flask application that communicates with a PostgreSQL database, storing and managing different kinds of data structures. It exposes multiple RESTful API routes for CRUD operations and a file export feature.

Technologies Used
-----------------

-   **Flask**: Web framework for building the API.
-   **Flask-SQLAlchemy**: ORM for handling database interactions.
-   **PostgreSQL**: Relational database for storing data.
-   **Docker**: Containerization of the application and database.
-   **SQLAlchemy**: Database ORM for interacting with PostgreSQL.

Installation & Setup
--------------------

### 1\. Clone the Repository

First, clone the repository to your local machine:

```
git clone <your-repository-url>
cd <your-repository-directory>

```

### 2\. Build and Run the Application with Docker

1.  Ensure Docker is installed on your machine.
2.  In your project directory, run the following command to build the Docker container:

```
docker-compose up --build

```

This command will:

-   Build the Flask app image.
-   Set up the PostgreSQL container as defined in the `docker-compose.yml` file.
-   Start the Flask app and PostgreSQL database in separate containers.

### 3\. Configure Database

The PostgreSQL URI is set in the Flask app (`app.config['SQLALCHEMY_DATABASE_URI']`) and must be configured based on your Docker setup (this is typically handled automatically by the Docker configuration).

**Note**: No need to manually set up the database. The Flask app will automatically create all necessary tables upon the first launch.

API Endpoints
-------------

### Enums Routes

-   **GET /enums**

    -   Retrieve a list of all enums.
-   **GET /enums/**

    -   Retrieve a specific enum by name.
-   **POST /enums**

    -   Add a new enum to the database. Example body:

        ```
        {
          "name": "enum_name",
          "reference": "enum_reference",
          "note": "Some note",
          "scope": "global",
          "size": 10,
          "additional_fields": {}
        }

        ```

-   **PUT /enums/**

    -   Update an existing enum. Example body:

        ```
        {
          "reference": "updated_reference",
          "note": "Updated note",
          "scope": "local",
          "size": 20,
          "additional_fields": {}
        }

        ```

-   **DELETE /enums/**

    -   Delete a specific enum by name.

### Bitfields Routes

-   **GET /bitfields**

    -   Retrieve a list of all bitfields.
-   **GET /bitfields/**

    -   Retrieve a specific bitfield by name.
-   **POST /bitfields**

    -   Add a new bitfield. Example body:

        ```
        {
          "fieldName": "field_name",
          "fieldDescription": "Description",
          "fieldNote": "Note",
          "fieldType": "int",
          "bit": 1,
          "startingBit": 0,
          "endingBit": 7,
          "referenceType": "enum"
        }

        ```

-   **PUT /bitfields/**

    -   Update an existing bitfield. Example body:

        ```
        {
          "fieldName": "updated_field_name",
          "fieldDescription": "Updated description",
          "fieldNote": "Updated note",
          "fieldType": "string",
          "bit": 2,
          "startingBit": 1,
          "endingBit": 8,
          "referenceType": "enum"
        }

        ```

-   **DELETE /bitfields/**

    -   Delete a specific bitfield by name.

### Objects Routes

-   **GET /objects**

    -   Retrieve a list of all objects.
-   **GET /objects/**

    -   Retrieve a specific object by name.
-   **POST /objects**

    -   Add a new object. Example body:

        ```
        {
          "name": "object_name",
          "properties": {"key": "value"}
        }

        ```

-   **PUT /objects/**

    -   Update an existing object. Example body:

        ```
        {
          "properties": {"updated_key": "updated_value"}
        }

        ```

-   **DELETE /objects/**

    -   Delete a specific object by name.

### Protoports Routes

-   **GET /protoports**

    -   Retrieve a list of all protoports.
-   **GET /protoports/**

    -   Retrieve a specific protoport by parent protocol.
-   **POST /protoports**

    -   Add a new protoport. Example body:

        ```
        {
          "parentprotocol": "HTTP",
          "portnum": 80
        }

        ```

-   **DELETE /protoports/**

    -   Delete a specific protoport by parent protocol.

### UserTypes Routes

-   **GET /usertypes**

    -   Retrieve a list of all usertypes.
-   **GET /usertypes/<type_name>**

    -   Retrieve a specific usertype by name.
-   **POST /usertypes**

    -   Add a new usertype. Example body:

        ```
        {
          "type_name": "admin",
          "func_name": "admin_function",
          "return_type": "string"
        }

        ```

-   **DELETE /usertypes/<type_name>**

    -   Delete a specific usertype by name.

### Export Data Route

-   **GET /export_data**
    -   Export all data in the database (enums, bitfields, objects, protoports, usertypes) to a `JSON` file. This file will be sent as a downloadable attachment.

Testing the API
---------------

You can test the API using tools like **Postman** or **cURL**. For example:

1.  To get all enums:

    ```
    curl http://localhost:5000/enums

    ```

2.  To add a new enum:

    ```
    curl -X POST http://localhost:5000/enums -H "Content-Type: application/json" -d '{"name": "new_enum", "reference": "ref_1", "note": "example", "scope": "global", "size": 5}'

    ```

Contributing
------------

1.  Fork this repository.
2.  Create your branch (`git checkout -b feature-name`).
3.  Commit your changes (`git commit -am 'Add new feature'`).
4.  Push to the branch (`git push origin feature-name`).
5.  Create a new Pull Request.
