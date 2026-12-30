# Qlik Cloud (V2) Connector Guide

The Qlik Cloud (V2) connector, based on the Public Connector SDK, catalogs your Qlik Cloud metadata, including sheets or applications, data model tables and fields, master dimensions and measures, and QVD files. It also enriches this metadata with lineage from source databases through QVD files to the sheets.

## Capability Overview

| Capability | Support |
| :--- | :--- |
| **Connection and Operations** | |
| Authentication (OAuth client credentials and API key) | :material-check-circle:{ .green } Supported |
| Inventory filtering | :material-check-circle:{ .green } Supported |
| Visualizations per sheet or per application | :material-check-circle:{ .green } Supported |
| **Objects and Metadata** | |
| Sheets or applications (visualizations) | :material-check-circle:{ .green } Supported |
| Data model tables and fields | :material-check-circle:{ .green } Supported |
| QVD files | :material-check-circle:{ .green } Supported |
| Master dimensions and measures | :material-check-circle:{ .green } Supported (as visualization fields) |
| Individual charts as catalog objects | :material-close-circle:{ .red } Not supported |
| **Lineage** | |
| Database tables to application tables | :material-check-circle:{ .green } Supported (field-to-field¹) |
| QVD files to application tables | :material-check-circle:{ .green } Supported (field-to-field¹) |
| Application tables, databases, and QVD files to QVD files | :material-check-circle:{ .green } Supported (field-to-field¹) |
| Application tables to visualizations | :material-check-circle:{ .green } Supported (field-to-field) |
| **Data** | |
| Data sampling | :material-close-circle:{ .red } Not supported |
| Data profiling | :material-close-circle:{ .red } Not supported |
| Data quality | :material-close-circle:{ .red } Not supported |

<small>¹ Field-level lineage depends on the field lineage graph returned by Qlik Cloud. When it is not available, lineage is provided at the **table** level only.</small>

## Prerequisites and Connection

### Prerequisites

Before creating the connection, make sure you have:

- A network route open between the scanner and your Qlik Cloud tenant (**port 443**, outbound), for both HTTPS and secure WebSocket (WSS) traffic.
- Qlik Cloud credentials: an **OAuth machine-to-machine client** or an **API key**. See [Connecting to Qlik Cloud](#connecting-to-qlik-cloud).
- Access for these credentials to the spaces, applications, and data files you want to catalog. See [Required Privileges](#required-privileges).

### Supported Versions

- **Qlik Cloud**: Cloud service.
- **Scanner**: Each plugin release requires a minimum scanner version. For more information about the required version, see [Connector Downloads](../zeenea-connectors-list.md).

### Installing the Plugin

The Qlik connector is distributed as a plugin. Download it from [Connector Downloads](../zeenea-connectors-list.md) and follow the instructions in [Installing and Configuring Connectors as a Plugin](../zeenea-connectors-install-as-plugin.md).

### Connecting to Qlik Cloud

The connection is declared in a configuration file in the scanner's `/connections` folder. For more information, see [Managing Connections](../../../features-applications/administration/zeenea-managing-connections.md).

`connection.url` is the address of your tenant, for example `https://<TENANT>.<REGION>.qlikcloud.com`.

Two authentication methods are supported, selected with `connection.auth_mode`:

- **OAuth (`oauth`)**: Create an OAuth machine-to-machine client in Qlik Cloud, then set `connection.oauth.client_id` and `connection.oauth.client_secret`. The connector requests and renews access tokens with the client credentials grant.
- **API key (`token`)**: Generate an API key and set it as `connection.token`. API keys expire, so rotation must be planned.

=== "OAuth"

    ```hocon
    name         = "Qlik Cloud"
    code         = "<CONNECTION_CODE>"
    connector_id = "qlik-cloud-v2"

    connection.url                 = "https://<TENANT>.<REGION>.qlikcloud.com"
    connection.auth_mode           = "oauth"
    connection.oauth.client_id     = "<CLIENT_ID>"
    connection.oauth.client_secret = "<CLIENT_SECRET>"
    ```

=== "API Key"

    ```hocon
    name         = "Qlik Cloud"
    code         = "<CONNECTION_CODE>"
    connector_id = "qlik-cloud-v2"

    connection.url        = "https://<TENANT>.<REGION>.qlikcloud.com"
    connection.auth_mode  = "token"
    connection.token      = "<API_KEY>"
    ```

!!! tip "Credentials and Secrets"
    Credentials can be resolved from the scanner's **Secret Manager** instead of being stored in clear text in the configuration file. This is a scanner capability.

!!! warning "Moving from the Previous Qlik Cloud Connector"
    `qlik-cloud-v2` is a new connector type, distinct from `qlik-cloud`. Its identification keys and properties differ, so the objects it imports are new catalog objects. Plan the migration of any documentation added to the objects imported by the previous connector.

    The `filter` property of the previous connector is not read. Rewrite it with `inventory_filters` (see [Filtering](#filtering)), otherwise every accessible object is cataloged.

## Detailed Capabilities and Configuration

For the full list of properties and defaults, see the [Configuration Reference](#configuration-reference).

### Connection and Operations

#### Authentication

OAuth and API key authentication are configured when declaring the connection. For more information, see [Connecting to Qlik Cloud](#connecting-to-qlik-cloud).

#### Report Level

> **Config:** `report_level` · **Default:** `sheet`

Defines what is cataloged as a visualization:

- **`sheet`**: One visualization per application sheet. The application itself is not cataloged as a separate object.
- **`application`**: One visualization per application, carrying the fields of all its sheets. Sheets are not cataloged.

Tables and QVD files are cataloged in the same way at both levels.

!!! warning
    Changing the report level on an existing connection replaces the visualizations: sheet and application objects have different identification keys.

#### Engine Access

> **Config:** `engine.enabled` · **Default:** `true`

The connector reads sheets, chart fields, and master items from the Qlik **Engine** over a secure WebSocket. It opens applications **without their data**. Every sheet visible to the credentials is cataloged, including private sheets.

When `engine.enabled` is `false`:

- At the `sheet` report level, **no visualization** is cataloged.
- At the `application` report level, applications are cataloged **without fields**.

#### Filtering

> **Config:** `inventory_filters`

Filters restrict the inventory to the objects you want to catalog, following the [Universal Filters](../../scanners/zeenea-universal-filters.md) syntax. Rules match the following criteria:

| Criteria | Applies to | Description |
| :--- | :--- | :--- |
| `space_name` | All objects | Space name. Objects of the personal space use `Personal`. |
| `type` | All objects | `sheet`, `application`, `table`, or `qvd`. |
| `application_name` | Sheets, applications, tables | Application name. |
| `sheet_name` | Sheets | Sheet title. |
| `table_name` | Tables | Data model table name. |
| `file_name` | QVD files | File name. |

Example that excludes the personal space:

```hocon
inventory_filters = [
  {
    id     = "reject_personal_space"
    action = REJECT
    rules {
      space_name = "Personal"
    }
  },
  {
    id     = "accept_others"
    action = ACCEPT
  }
]
```

### Objects and Metadata

The connector maps Qlik Cloud objects to catalog objects as follows:

| Qlik Cloud Object | Imported into the Platform as |
| :--- | :--- |
| Sheet, or application (depending on the report level) | **Visualization** |
| Data model field used by charts, master dimension, master measure | **Visualization field** |
| Data model table | **Dataset** |
| Data model table field | **Field** |
| QVD file | **Dataset** |

The tenant is cataloged as a single data source named `Qlik Cloud - <host>`.

**Visualization** — A sheet or an application:

- **Name and description** — Sheet title and description (the application description when the sheet has none), or application name and description.
- **Contact** — Application owner, with the *Owner* role, when an email address is available.
- **Properties** — *Application Name*, *Application Id*, *Space* (link to the space), *Space Id*, *Created At*, *Updated At*, *Reloaded At*, and *Created By*. Dates and creator are those of the application.
- **Access URL** — Link to the sheet in Qlik Cloud (sheet report level only).

**Visualization field** — The *Kind* property gives its nature:

- **Field**: A data model field used by the charts or their master items, with its type.
- **Dimension**: A master dimension (single, drill-down, or cyclic).
- **Measure**: A master measure.

Master items also carry *Expression*, *Grouping*, *Number Format*, *Origin*, and *Qlik Tags*, when available. To limit the kinds of fields extracted, set `engine.field_kinds`, for example `"dimension, measure"`.

**Dataset (data model table)**:

- **Name and description** — Table name and comment.
- **Primary key** — Fields that Qlik tags as keys (`$key`).
- **Properties** — *Application Name*, *Application Id*, *Space*, *Space Id*, *Number of Rows*, and *Byte Size*.

**Field**:

- **Name and description** — Field name and comment.
- **Type** — Data type derived from the Qlik tags, which are kept as the native type.
- **Nullable** — `false` for key fields, `true` otherwise.
- **Position** — The field index in the table.

**Dataset (QVD file)**:

- **Name and description** — File name and description.
- **Fields** — Name, type, nullability, and position.
- **Contact** — File owner, when an email address is available.
- **Properties** — *Space*, *Space Id*, *Number of Rows*, *Byte Size*, *Updated At*, and *Created By*.

!!! note
    A QVD file that is loaded by a cataloged application but cannot be read by the connector's credentials is imported as a minimal dataset, built from the lineage information. It has no lineage of its own, and its field types are unknown.

#### Identification Keys

Each catalog object carries an **identification key** generated by the connector. For more information, see [Identification Keys](../../../features-applications/studio/stewardship/zeenea-identification-keys.md).

| Object | Identification Key | Components |
| :--- | :--- | :--- |
| Data source | `qlik-cloud/host` | **host**: host name of the tenant |
| Visualization (sheet) | `application_id/sheet_id` | **application_id**: application <br/>**sheet_id**: sheet |
| Visualization (application) | `application_id` | **application_id**: application |
| Dataset (table) | `application_id/table_name` | **application_id**: application <br/>**table_name**: data model table name |
| Dataset (QVD file) | `data_file_qri` | **data_file_qri**: Qlik resource identifier of the file |
| Field | Key of its parent `/field_key` | …plus **field_key**: field name, or `master:<id>` for a master item |

### Lineage

Lineage is carried directly by datasets and fields: each object references the datasets and fields it is built from. No data process is created. The connector keeps **direct** sources only.

#### Database Tables to Application Tables

The connector resolves the database tables that an application loads through Qlik **data connections**:

- Snowflake
- Databricks
- Google BigQuery
- Microsoft SQL Server and other relational databases recognized from the data connection

The referenced tables and columns are linked to the catalog objects imported by the connector of the source system, when that system is also cataloged.

Sources that are not resolved through a supported data connection are not linked.

#### QVD Files

- **QVD file → application table**: The application table references the QVD file it loads.
- **Application table → QVD file**: The QVD file references the application table stored into it.
- **Qlik Script → QVD file**: Qlik Scripts are not cataloged. The QVD file references what the script loaded: database tables, other QVD files, or application tables.

#### Visualizations

Each visualization references **all the tables** of its application's data model, including tables that no chart uses. Each visualization field references the table fields it is built from.

## Required Privileges

The connector does not modify any Qlik Cloud content. The credentials only see what they are granted: give the OAuth client or the API key owner access to the shared and managed spaces to catalog, including their data files. Content of other users' personal spaces is not visible unless your tenant permissions allow it.

For OAuth authentication, configure the following scopes on the OAuth client:

- `user_default`
- `admin_classic`
- `admin.apps`
- `apps`

The connector calls the following Qlik Cloud APIs:

| API | Usage |
| :--- | :--- |
| `POST /oauth/token` | OAuth access token (OAuth mode only) |
| `GET /api/v1/items` | Applications and data files |
| `GET /api/v1/spaces` | Space names |
| `GET /api/v1/apps/{appId}` | Application metadata |
| `GET /api/v1/apps/{appId}/data/metadata` | Data model tables and fields |
| `GET /api/v1/data-sets/{dataSetId}` | QVD file schema and figures |
| `GET /api/v1/data-connections` | Source databases of the lineage |
| `GET /api/v1/lineage-graphs/nodes/{qri}` | Lineage of applications and QVD files |
| `GET /api/v1/users/{userId}` | Owner name and email address |
| Engine WebSocket `/app/{appId}` | Sheets, chart fields, and master items |

## Configuration Reference

| Property | Default | Required | Description |
| :--- | :--- | :--- | :--- |
| **General** | | | |
| `name` | — | Yes | Display name shown to catalog users. |
| `code` | — | Yes | Unique connection identifier. Do not change after registration. |
| `connector_id` | — | Yes | Connector type. Must be `qlik-cloud-v2`. |
| `enabled` | `true` | No | Whether the connection is active. |
| **Connection** | | | |
| `connection.url` | — | Yes | Tenant URL. |
| `connection.auth_mode` | — | Yes | `oauth` or `token` (lowercase). |
| `connection.oauth.client_id` | — | Conditional | OAuth client ID. Required in `oauth` mode. |
| `connection.oauth.client_secret` | — | Conditional | OAuth client secret. Required in `oauth` mode. |
| `connection.token` | — | Conditional | API key. Required in `token` mode. |
| **Content** | | | |
| `report_level` | `sheet` | No | `sheet` or `application`. See [Report Level](#report-level). |
| `engine.enabled` | `true` | No | Read sheets and chart fields from the Engine. See [Engine Access](#engine-access). |
| `engine.field_kinds` | `field, dimension, measure` | No | Comma-separated list of the visualization field kinds to extract. |
| **Filtering** | | | |
| `inventory_filters` | *(none)* | No | Which objects are cataloged (`ACCEPT` / `REJECT`). See [Filtering](#filtering). |
| **TLS** | | | |
| `tls.truststore.path` | — | No | Truststore file, required when the server certificate is issued by a private authority. |
| `tls.truststore.password` | — | No | Truststore password. |
| `tls.truststore.type` | *(from file extension)* | No | `PKCS12` or `JKS`. |
| **Proxy** | | | |
| `proxy.scheme` | — | No | `http` or `https`. |
| `proxy.hostname` | — | No | Proxy address. |
| `proxy.port` | — | No | Proxy port. |
| `proxy.username` | — | No | Proxy username. |
| `proxy.password` | — | No | Proxy password. |

!!! note
    The `proxy.*` settings are not passed to the Engine WebSocket connection. If the scanner cannot reach the tenant directly, sheets and chart fields may not be extracted.

## Troubleshooting

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| The connection is rejected at startup. | `connection.auth_mode` is missing or invalid, or a credential required by the selected mode is empty. | Set `oauth` or `token` and the matching credentials. See [Connecting to Qlik Cloud](#connecting-to-qlik-cloud). |
| The connection is rejected at startup with an invalid endpoint. | `connection.url` is not a URL with a host. | Use the full tenant URL, including `https://`. |
| Spaces, applications, or QVD files are missing. | The credentials cannot access them, or a filter rejects them. | Grant access to the space and review `inventory_filters`. See [Required Privileges](#required-privileges). |
| Tables are cataloged but no sheet is. | `engine.enabled` is `false`, or the Engine WebSocket cannot be reached or opened. | Enable the Engine, allow WSS traffic, and check the scanner logs. See [Engine Access](#engine-access). |
| Lineage to a source database is missing. | The data connection is not readable, its type is not supported, or the source system is not cataloged. | Grant access to the data connection and catalog the source system. See [Lineage](#lineage). |
| Lineage stays at the table level. | Qlik Cloud returned no field lineage graph. | No configuration change applies. |
