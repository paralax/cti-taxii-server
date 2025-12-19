PostgreSQL Backend
===================

The PostgreSQL backend provides a more robust and scalable alternative to the Memory and MongoDB backends. It uses SQLAlchemy to interact with a PostgreSQL database, providing a persistent and reliable storage solution for your TAXII server.

Installation
------------

To use the PostgreSQL backend, you first need to install the necessary dependencies:

.. code-block:: bash

   $ pip install medallion[postgres]

This will install SQLAlchemy and the `psycopg2-binary` driver.

Configuration
-------------

To configure the PostgreSQL backend, you need to add a `backend` section to your `medallion` configuration file. The `module_class` should be set to `PostgresBackend`, and you must provide a `uri` for your PostgreSQL database.

Here is an example configuration:

.. code-block:: json

   {
       "backend": {
           "module_class": "PostgresBackend",
           "uri": "postgresql://user:password@localhost:5432/medallion"
       }
   }

The `uri` should be a valid PostgreSQL connection string.

Database Schema
---------------

The PostgreSQL backend uses the following schema to store TAXII data:

*   **api_roots**: Stores information about each API root.
*   **collections**: Stores information about each collection.
*   **objects**: Stores the STIX objects.
*   **manifests**: Stores the manifest records for each object.
*   **statuses**: Stores the status of add_objects requests.

When the backend is initialized, it will automatically create these tables if they do not already exist.
