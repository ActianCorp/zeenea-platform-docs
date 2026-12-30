# Qlik Sense (V2) Connector Guide

The Qlik Sense (V2) connector, based on the Public Connector SDK, catalogs the metadata of your Qlik Sense Enterprise on Windows published applications, including sheets or applications, data model tables, and fields. It also enriches this metadata with lineage from source databases to the sheets.

## Capability Overview

| Capability | Support |
| :--- | :--- |
| **Connection and Operations** | |
| Authentication (client certificate and HTTP header) | :material-check-circle:{ .green } Supported |
| Inventory filtering | :material-check-circle:{ .green } Supported |
| Visualizations per sheet or per application | :material-check-circle:{ .green } Supported |
| **Objects and Metadata** | |
| Sheets or applications (visualizations) | :material-check-circle:{ .green } Supported |
| Data model tables and fields | :material-check-circle:{ .green } Supported¹ |
| Chart fields | :material-check-circle:{ .green } Supported¹ |
| Unpublished applications | :material-close-circle:{ .red } Not supported |
| Individual charts as catalog objects | :material-close-circle:{ .red } Not supported |
| QVD files as catalog objects | :material-close-circle:{ .red } Not supported |
| **Lineage** | |
| Database tables to application tables | :material-check-circle:{ .green } Supported¹ (field-to-field²) |
| Application tables to visualizations | :material-check-circle:{ .green } Supported¹ (field-to-field) |
| QVD and other file sources | :material-close-circle:{ .red } Not supported |
| **Data** | |
| Data sampling | :material-close-circle:{ .red } Not supported |
| Data profiling | :material-close-circle:{ .red } Not supported |
| Data quality | :material-close-circle:{ .red } Not supported |

<small>¹ Requires `engine.load_data = true`, which is **off by default**. See [Engine Access](#engine-access).<br/>² Field-level lineage depends on how the load script is written. See [Lineage](#lineage).</small>

## Prerequisites and Connection

### Prerequisites

Before creating the connection, make sure you have:

- A network route open between the scanner and Qlik Sense, for HTTPS and secure WebSocket traffic:
    - **Certificate authentication**: the Repository Service (QRS) and Engine ports, typically **4242** and **4747** on a default installation.
    - **Header authentication**: the proxy port, typically **443**.
- Credentials: an exported **client certificate**, or a **virtual proxy with header authentication**. See [Connecting to Qlik Sense](#connecting-to-qlik-sense).
- A Qlik user with read access to the applications and sheets you want to catalog. See [Required Privileges](#required-privileges).

### Supported Versions

- **Qlik Sense**: Qlik Sense Enterprise on Windows.
- **Scanner**: Each plugin release requires a minimum scanner version. For more information about the required version, see [Connector Downloads](../zeenea-connectors-list.md).

### Installing the Plugin

The Qlik connector is distributed as a plugin. Download it from [Connector Downloads](../zeenea-connectors-list.md) and follow the instructions in [Installing and Configuring Connectors as a Plugin](../zeenea-connectors-install-as-plugin.md).

### Connecting to Qlik Sense

The connection is declared in a configuration file in the scanner's `/connections` folder. For more information, see [Managing Connections](../../../features-applications/administration/zeenea-managing-connections.md).

Two authentication methods are supported. Configure **only one** of them:

- **Client certificate (recommended)**: The connector connects to the QRS and Engine services with a client certificate exported from the Qlik Management Console, and acts as the Qlik user defined by `connection.auth.user_directory` and `connection.auth.user_id`. `connection.websocket.url` is required unless `engine.enabled` is `false`.
- **HTTP header**: The connector goes through a virtual proxy configured for header authentication, and sends the header defined by `connection.auth.key` and `connection.auth.value`.

!!! warning "Protect Header Authentication"
    With header authentication, any client that can send the header can act as the corresponding user. Restrict network access to the virtual proxy, use HTTPS, and handle the header value as a secret.

=== "Client Certificate (Recommended)"

    ```hocon
    name         = "Qlik Sense"
    code         = "<CONNECTION_CODE>"
    connector_id = "qlik-sense"

    connection.url                 = "https://<QLIK_HOST>:4242"
    connection.websocket.url       = "wss://<QLIK_HOST>:4747"
    connection.auth.user_directory = "<USER_DIRECTORY>"
    connection.auth.user_id        = "<USER_ID>"

    tls.client_cert.path = "/etc/qlik/client.pem"
    tls.client_key.path  = "/etc/qlik/client_key.pem"
    tls.root_cert.path   = "/etc/qlik/root.pem"

    engine.load_data = true   # required for tables, fields, and lineage
    ```

=== "HTTP Header"

    ```hocon
    name         = "Qlik Sense"
    code         = "<CONNECTION_CODE>"
    connector_id = "qlik-sense"

    connection.url        = "https://<QLIK_HOST>/<VIRTUAL_PROXY_PREFIX>"
    connection.auth.key   = "<HEADER_NAME>"
    connection.auth.value = "<USER_DIRECTORY>\\<USER_ID>"

    engine.load_data = true   # required for tables, fields, and lineage
    ```

In certificate mode, you can provide the certificate and key either as PEM files (`tls.client_cert.path` and `tls.client_key.path`) or as a keystore (`tls.keystore.path`).

The expected header value depends on the configuration of your virtual proxy.

!!! tip "Credentials and Secrets"
    Credentials can be resolved from the scanner's **Secret Manager** instead of being stored in clear text in the configuration file. This is a scanner capability.

## Detailed Capabilities and Configuration

For the full list of properties and defaults, see the [Configuration Reference](#configuration-reference).

### Connection and Operations

#### Authentication

Certificate and header authentication are configured when declaring the connection. For more information, see [Connecting to Qlik Sense](#connecting-to-qlik-sense).

#### Report Level

> **Config:** `report_level` · **Default:** `sheet`

Defines what is cataloged as a visualization:

- **`sheet`**: One visualization per sheet of the published applications.
- **`application`**: One visualization per published application, carrying the fields of all its sheets. Sheets are not cataloged.

!!! warning
    Changing the report level on an existing connection replaces the visualizations: sheet and application objects have different identification keys.

#### Engine Access

> **Config:** `engine.enabled` (default: `true`), `engine.load_data` (default: `false`)

The connector reads data model tables, chart fields, and lineage from the Qlik **Engine** over a WebSocket. The Engine only lists the tables of a **loaded** data model:

| Settings | What is cataloged |
| :--- | :--- |
| `engine.enabled = false` | Visualizations only, without fields or lineage |
| `engine.load_data = false` (default) | Visualizations only, without fields or lineage |
| `engine.load_data = true` | Visualizations, tables, fields, and lineage |

!!! warning "Server Memory"
    With `engine.load_data = true`, the connector loads each application with its data into the Qlik Sense server memory. Assess the impact on the server and schedule extractions accordingly. The connector extracts metadata only.

Two settings protect long extractions:

- `engine.timeout_seconds`: Time the Engine can take to answer one call, including opening an application (default: `30`). Increase it for large applications.
- `engine.max_consecutive_failures`: Number of consecutive applications that can fail on a connection error or timeout before the connector stops querying the Engine for the current run (default: `3`). A failed application is not retried.

#### Filtering

> **Config:** `inventory_filters`

Filters restrict the inventory to the objects you want to catalog, following the [Universal Filters](../../scanners/zeenea-universal-filters.md) syntax. Rules match the following criteria:

| Criteria | Applies to | Description |
| :--- | :--- | :--- |
| `type` | All objects | `sheet`, `application`, or `table`. |
| `application_name` | All objects | Application name. |
| `sheet_name` | Sheets | Sheet name. |
| `table_name` | Tables | Data model table name. |

Example that catalogs a single application:

```hocon
inventory_filters = [
  {
    id     = "accept_sales"
    action = ACCEPT
    rules {
      application_name = "Sales"
    }
  },
  {
    id     = "reject_others"
    action = REJECT
  }
]
```

### Objects and Metadata

The connector maps Qlik Sense objects to catalog objects as follows:

| Qlik Sense Object | Imported into the Platform as |
| :--- | :--- |
| Sheet, or application (depending on the report level) | **Visualization** |
| Data model field used by the charts | **Visualization field** |
| Data model table | **Dataset** |
| Data model table field | **Field** |

The server is cataloged as a single data source named `Qlik Sense - <host>`.

**Visualization (sheet)**:

- **Name and description** — From the sheet.
- **Access URL** — Link to the sheet on the Qlik Sense host.
- **Properties** — *Application Name*, *Application Id*, *Creation Date*, *Modification Date*, *Publish Date* (published sheets), *Reloaded At*, *Stream*, and *Owner*. Reload date, stream, and owner are those of the application.

**Visualization (application)**:

- **Name** — Application name.
- **Properties** — *Application Name*, *Application Id*, *Reloaded At*, *Stream*, and *Owner*.

**Dataset** — A data model table:

- **Name and description** — Table name and comment.
- **Primary key** — Fields that Qlik reports as primary or perfect keys.
- **Properties** — *Application Name*, *Application Id*, *Number of Rows*, *Reloaded At*, and *Qlik Tags*.

**Field**:

- **Name and description** — Field name and comment.
- **Type** — Data type derived from the Qlik tags, which are kept as the native type.
- **Nullable** — Whether the field contains null values, as reported by the Engine.
- **Position** — The field index in the table.

#### Identification Keys

Each catalog object carries an **identification key** generated by the connector. For more information, see [Identification Keys](../../../features-applications/studio/stewardship/zeenea-identification-keys.md).

| Object | Identification Key | Components |
| :--- | :--- | :--- |
| Visualization (sheet) | `application_id/sheet_id` | **application_id**: application <br/>**sheet_id**: sheet |
| Visualization (application) | `application_id` | **application_id**: application |
| Dataset | `application_id/table_name` | **application_id**: application <br/>**table_name**: data model table name |
| Field | Key of its parent `/field_key` | …plus **field_key**: field name |

### Lineage

> **Config:** `engine.load_data = true`

Lineage is carried directly by datasets and fields: each object references the datasets and fields it is built from. No data process is created.

#### Database Tables to Application Tables

The connector analyzes the database `SELECT` statements of each application's load script and the data connections they use.

Supported data connections are those of the Qlik ODBC Connector Package, and OLE DB connections to Microsoft SQL Server and Oracle, with the following databases:

| | | |
| :--- | :--- | :--- |
| Amazon Athena | Amazon Redshift | Apache Hive |
| Databricks | Denodo | Google BigQuery |
| Greenplum | MariaDB | Microsoft SQL Server |
| MySQL | Netezza | Oracle |
| PostgreSQL | Snowflake | Teradata |

The referenced tables and columns are linked to the catalog objects imported by the connector of the source system, when that system is also cataloged.

The connector does not link:

- DSN-based connections, which do not expose the server.
- Files (QVD, CSV, spreadsheets, and others), `RESIDENT`, `INLINE`, and `AUTOGENERATE` loads.

The precision of the lineage depends on the load script:

- **Field level**: The statement reads a single source table, its target Qlik table can be identified, and its columns are listed explicitly in the `SELECT` or `LOAD` clause.
- **Table level**: Wildcard selections without an explicit `LOAD` list, several source tables, `Crosstable`, `Generic`, `Hierarchy`, or `IntervalMatch` prefixes, and statements that cannot be fully parsed.
- **Application level**: If the target table of a database load cannot be identified, every table of the application references every source table of the application, without field lineage.

!!! tip
    To get the most precise lineage, label each load (`Sales: SQL SELECT ...`) and list the columns explicitly.

#### Visualizations

Each visualization references **all the tables** of its application's data model, including tables that no chart uses. Each visualization field references the table fields that carry its name.

## Required Privileges

The connector does not modify any Qlik Sense content. The Qlik user it acts as, defined by the certificate identity or by the header value, only sees what security rules allow. This user needs read access to the applications and sheets to catalog, and must be able to open these applications in the Engine.

The connector calls the following Qlik Sense APIs:

| API | Usage |
| :--- | :--- |
| `GET /qrs/app/full` | Published applications |
| `GET /qrs/app/object/full` | Sheets |
| Engine: `OpenDoc`, `GetTablesAndKeys` | Data model tables and fields |
| Engine: `GetAllInfos` and object reads | Fields used by the sheets |
| Engine: `GetLineage`, `GetConnections`, `GetScript` | Lineage |

Data connection credentials are never imported.

## Configuration Reference

| Property | Default | Required | Description |
| :--- | :--- | :--- | :--- |
| **General** | | | |
| `name` | — | Yes | Display name shown to catalog users. |
| `code` | — | Yes | Unique connection identifier. Do not change after registration. |
| `connector_id` | — | Yes | Connector type. Must be `qlik-sense`. |
| `enabled` | `true` | No | Whether the connection is active. |
| **Connection** | | | |
| `connection.url` | — | Yes | QRS URL (certificate mode) or virtual proxy URL (header mode). |
| `connection.websocket.url` | *(`connection.url`)* | Conditional | Engine URL (`http`, `https`, `ws`, or `wss`), without query or fragment. Required in certificate mode unless `engine.enabled` is `false`. |
| **Certificate Authentication** | | | |
| `connection.auth.user_directory` | — | Conditional | User directory of the Qlik user. |
| `connection.auth.user_id` | — | Conditional | ID of the Qlik user. |
| `tls.client_cert.path` | — | Conditional | Client certificate file. |
| `tls.client_key.path` | — | Conditional | Client private key file. |
| `tls.key.password` | — | No | Password of the private key. |
| `tls.keystore.path` | — | Conditional | Keystore holding the client certificate, as an alternative to the two files. |
| `tls.keystore.password` | — | No | Keystore password. |
| **Header Authentication** | | | |
| `connection.auth.key` | — | Conditional | Header name. |
| `connection.auth.value` | — | Conditional | Header value. |
| **Content** | | | |
| `report_level` | `sheet` | No | `sheet` or `application`. See [Report Level](#report-level). |
| `engine.enabled` | `true` | No | Use the Engine. See [Engine Access](#engine-access). |
| `engine.load_data` | `false` | No | Load application data, required for tables, fields, and lineage. |
| `engine.timeout_seconds` | `30` | No | Timeout of each Engine call. Strictly positive integer. |
| `engine.max_consecutive_failures` | `3` | No | Consecutive Engine failures before giving up. Strictly positive integer. |
| **Filtering** | | | |
| `inventory_filters` | *(none)* | No | Which objects are cataloged (`ACCEPT` / `REJECT`). See [Filtering](#filtering). |
| **TLS** | | | |
| `tls.root_cert.path` | — | No | Certificate authority file used to verify the server. |
| `tls.truststore.path` | — | No | Truststore, as an alternative to the authority file. |
| `tls.truststore.password` | — | No | Truststore password. |
| `tls.truststore.type` | *(from file extension)* | No | `PKCS12` or `JKS`. |
| **Proxy** | | | |
| `proxy.scheme` | — | No | `http` or `https`. |
| `proxy.hostname` | — | No | Proxy address. |
| `proxy.port` | — | No | Proxy port. |
| `proxy.username` | — | No | Proxy username. |
| `proxy.password` | — | No | Proxy password. |

!!! note
    The `proxy.*` settings are not passed to the Engine WebSocket connection. The scanner must be able to reach the Engine directly.

## Troubleshooting

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| The connection is rejected because both authentication modes are configured. | Certificate and header properties are both set. | Keep only one method. |
| The connection is rejected in certificate mode. | The client certificate, the user identity, or `connection.websocket.url` is missing. The user identity accepts printable ASCII characters only, without `;`. | Complete the certificate configuration. See [Connecting to Qlik Sense](#connecting-to-qlik-sense). |
| Sheets are cataloged, but no table, field, or lineage is. | `engine.load_data` is `false`, or the Engine cannot be reached. | Set `engine.load_data = true` and check the WebSocket URL and port. See [Engine Access](#engine-access). |
| Some applications have no table, or the Engine stops being queried during a run. | Applications exceed the timeout, or the server does not respond. | Increase `engine.timeout_seconds` and check the server resources. |
| Applications or sheets are missing. | The application is not published, the user cannot read it, or a filter rejects it. | Publish the application, review the security rules and `inventory_filters`. |
| Lineage to a source database is missing. | DSN or unsupported connection, file-based load, or source system not cataloged. | Use a supported data connection and catalog the source system. See [Lineage](#lineage). |
| Lineage links every table to every source. | The target table of a database load cannot be identified. | Label the loads in the script. See [Lineage](#lineage). |
