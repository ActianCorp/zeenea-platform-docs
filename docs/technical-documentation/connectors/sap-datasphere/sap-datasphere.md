# SAP Datasphere Connector Guide

The SAP Datasphere connector, based on the Public Connector SDK and the Bluetelligence Metadata API, catalogs your SAP Datasphere metadata: tables, remote tables, views, analytic models, and their fields. It also imports table-level lineage into views.

The Bluetelligence Metadata API (the *extractor*) reads SAP Datasphere and writes XML files. The connector runs the extractor, or reads files it has already produced, and imports them into the catalog.

## Capability Overview

| Capability | Support |
| :--- | :--- |
| **Connection and Operations** | |
| Authentication (OAuth technical user, handled by the extractor) | :material-check-circle:{ .green } Supported |
| Running the extractor at each synchronization | :material-check-circle:{ .green } Supported |
| Reading pre-extracted files (no extractor command) | :material-check-circle:{ .green } Supported |
| Several tenants (one connection per tenant) | :material-check-circle:{ .green } Supported |
| Filtering (inventory) | :material-check-circle:{ .green } Supported |
| **Objects and Metadata** | |
| Tables, remote tables, views, analytic models, and their fields | :material-check-circle:{ .green } Supported |
| Field descriptions | :material-check-circle:{ .green } Supported |
| Object descriptions | :material-close-circle:{ .red } Not supported |
| Data access controls, intelligent lookups | :material-close-circle:{ .red } Not supported |
| **Lineage** | |
| Table, remote table, or view to view | :material-check-circle:{ .green } Supported (table-to-table) |
| Analytic model lineage | :material-close-circle:{ .red } Not supported |
| **Data** | |
| Data sampling | :material-close-circle:{ .red } Not supported |
| Data profiling | :material-close-circle:{ .red } Not supported |

## Prerequisites and Connection

### Prerequisites

Before creating the connection, make sure you have:

- The Bluetelligence Metadata API, with a valid Bluetelligence license, installed where the scanner can run it (or a folder of files it has already extracted).
- Outbound HTTPS access from the extractor host to your SAP Datasphere tenant URL and OAuth token URL.
- A SAP Datasphere OAuth client with the purpose **Technical User**. See [Required Privileges](#required-privileges).

### Supported Versions

- **SAP Datasphere**: Cloud service.
- **Bluetelligence Metadata API**: See the [Bluetelligence documentation for SAP Datasphere](https://mapi-docu.bluetelligence.de/metadata-api/v1.9/datasphere) (version 1.9).

### Installing the Plugin

The SAP Datasphere connector is part of the Bluetelligence connector plugin (`bluetelligence-connector-plugin`), version 1.1.0 or later, which also contains the [SAP BW (Bluetelligence)](../sap-bw-bluetelligence/sap-bw-bluetelligence.md) connector. Download it from [Connector Downloads](../connectors-list.md) and follow the instructions in [Installing and Configuring Connectors as a Plugin](../connectors-install-as-plugin.md).

### Configuring the Extractor

The SAP Datasphere credentials are configured in the extractor's `appsettings.json` file, not in the scanner connection file.

For each tenant, the extractor configuration holds the following values:

| Key | Description |
| :--- | :--- |
| `Url` | URL of the SAP Datasphere tenant. |
| `AuthorizationUrl` | OAuth authorization URL of the tenant. |
| `TokenUrl` | OAuth token URL of the tenant. |
| `ClientId` | ID of the OAuth client. |
| `RedirectUrl` | Redirect URL of the OAuth client, for example `http://localhost:8089`. |
| `EncryptedSecret` | Filled in by the extractor. Do not set it manually. |

For the exact file structure, see the [Bluetelligence documentation](https://mapi-docu.bluetelligence.de/metadata-api/v1.9/datasphere).

!!! warning "Run the Extractor Once by Hand"
    The extractor asks for the client secret at its first start, then stores it encrypted. This first authentication may be interactive. Run the extractor manually, as the user that runs the scanner, before the scanner runs it unattended.

### Connecting to SAP Datasphere

The connection is declared in a configuration file in the scanner's `/connections` folder.

=== "Run the extractor"

    ```hocon
    name         = "<CONNECTION_NAME>"
    code         = "<CONNECTION_CODE>"
    connector_id = "bluetelligence-sap-datasphere"

    connection.path                = "<EXTRACTOR_OUTPUT_FOLDER>"
    connection.synchronize.cmd     = "<EXTRACTOR_FOLDER>/DataLineage.sh extract-all --dsp-url <DATASPHERE_URL>"
    connection.synchronize.timeout = 300
    ```

=== "Read existing files"

    ```hocon
    name         = "<CONNECTION_NAME>"
    code         = "<CONNECTION_CODE>"
    connector_id = "bluetelligence-sap-datasphere"

    connection.path = "<FOLDER_CONTAINING_THE_XML_FILES>"
    ```

On Windows, use `DataLineage.cmd` instead of `DataLineage.sh`. For the command options, see the [Bluetelligence documentation](https://mapi-docu.bluetelligence.de/metadata-api/v1.9/commands-of-metadata-api).

The command behaves as follows:

- The connector starts it directly, without a shell. Pipes, redirections, and environment variables are not interpreted. Enclose arguments that contain spaces in quotes.
- A non-zero exit code or a timeout fails the synchronization.
- The extractor output is written to the scanner logs, and the command line is logged when it fails. Do not put secrets in it.

!!! note "Output Folder"
    - The extractor must write its files to the folder set in `connection.path`.
    - The connector reads every `.xml` file in that folder and does not delete old files. Use one dedicated folder per connection.

## Detailed Capabilities and Configuration

For the full list of properties and defaults, see the [Configuration Reference](#configuration-reference).

### Connection and Operations

#### Authentication

The extractor authenticates to SAP Datasphere with the OAuth client. The connector does not read or store any SAP credential. See [Configuring the Extractor](#configuring-the-extractor).

#### Extraction Modes

> **Config:** `connection.synchronize.cmd` · **Default:** empty

When a command is set, the connector runs the extractor at each synchronization, then imports the files. When it is empty, the connector only imports the files present in `connection.path`, and refreshing them is your responsibility.

#### Several Tenants

Declare one connection per SAP Datasphere tenant, each with its own output folder. Each connection appears with a data source named **SAP Datasphere**.

#### Filtering

> **Config:** `inventory_filters`

Filters restrict which objects are cataloged, following the [Universal Filters](../../scanners/universal-filters.md) syntax.

The following rule keys are supported:

| Rule Key | Matches |
| :--- | :--- |
| `Space` | The SAP Datasphere space. |
| `Type` | The object type: `Table`, `RemoteTable`, `View`, or `AnalyticModel`. |
| `"Technical Name"` | The technical name of the object. |
| `Label` | The business name of the object. |
| `item_id` | The identification key, `object\|type\|space`. |

For example, to catalog only the objects of one space:

```hocon
inventory_filters = [
  {
    id     = "accept_space"
    action = ACCEPT
    rules {
      Space = "<SPACE_NAME>"
    }
  }
]
```

Filters are applied to the extracted objects. They do not reduce what the extractor reads from SAP Datasphere.

### Objects and Metadata

The connector maps SAP Datasphere objects to catalog objects as follows:

| SAP Datasphere object | Imported into the platform as |
| :--- | :--- |
| Table, remote table, view, analytic model | **Dataset** |
| Column, or analytic model attribute or measure | **Field** |

Other object types are ignored. The scanner logs a warning for each ignored type.

By default, the extractor skips objects with the `NotDeployed` status, so they do not reach the catalog.

**Dataset**: A table, remote table, view, or analytic model:

- **Name**: Technical name. Objects without a technical name are ignored.
- **Type**: `Table`, `RemoteTable`, `View`, or `AnalyticModel`
- **Space**: SAP Datasphere space
- **Technical Name**
- **Label**: Business name of the object

**Field**:

- **Name**: Technical name. Fields without a technical name are ignored.
- **Description**: Imported when it differs from the technical name
- **Type**: Mapped data type and native SAP type
- **Position**: Order of the field in the extracted files
- **Technical Name**
- **Role**: Role of the field as reported by the extractor, for example `Dimension`
- **Length**: When provided

#### Analytic Models

The attributes and measures of an analytic model are imported as its fields. Each dimension appears as a field of the analytic model, not as a separate dataset. Variables and filters are not imported.

#### Data Types

| SAP data type | Catalog data type |
| :--- | :--- |
| `String`, `LargeString` | String |
| `Integer` | Integer |
| `Integer64` | Long |
| `hana.SMALLINT` | Short |
| `hana.TINYINT` | Byte |
| `hana.REAL` | Float |
| `Double`, `DecimalFloat` | Double |
| `Decimal`, `hana.SMALLDECIMAL` | BigDecimal |
| `Date` | Date |
| `Time` | Time |
| `DateTime`, `Timestamp` | Timestamp |
| `Boolean` | Boolean |
| `Binary`, `LargeBinary`, `hana.BINARY` | Binary |
| `hana.ST_POINT` | GeoPoint |
| `hana.ST_GEOMETRY` | GeoShape |
| Any other value, including `UUID` | Unknown |

The native type is the SAP data type. If a field has none, its role is used, or `UNKNOWN`.

#### Identification Keys

Each catalog object carries an **identification key** generated by the connector. For more information, see [Identification Keys](../../../features-applications/studio/stewardship/identification-keys.md).

| Object | Identification key | Components |
| :--- | :--- | :--- |
| Dataset | `object\|type\|space` | **object**: technical name · **type**: object type · **space**: space name |
| Field | `field\|object\|type\|space` | …plus **field**: field name |

### Lineage

#### Views

Source tables, remote tables, and views are linked directly to the **view** that uses them, at table level. No configuration is required.

The following relations are not imported:

- Relations into or out of an analytic model
- Relations into a table or remote table
- Relations from objects that are not imported, such as intelligent lookups and data access controls

## Required Privileges

The SAP Datasphere privileges are those required by the Bluetelligence extractor. In SAP Datasphere, create an OAuth client with the purpose **Technical User**, assign it the **DW Modeler** role template, and give its user access to every space you want to catalog.

For the detailed list of authorizations, see [Rights and authorization for SAP Datasphere](https://mapi-docu.bluetelligence.de/metadata-api/v1.9/rights-and-authorization-sap-datasphere) in the Bluetelligence documentation.

!!! note
    The DW Modeler role template includes write permissions. Review it against your security policy.

## Configuration Reference

The table below lists the properties available in a SAP Datasphere connection file.

| Property | Default | Required | Description |
| :--- | :--- | :--- | :--- |
| **General** | | | |
| `name` | — | Yes | Display name shown to catalog users. |
| `code` | — | Yes | Unique connection identifier. Do not change after registration. |
| `connector_id` | — | Yes | Connector type. Must be `bluetelligence-sap-datasphere`. |
| `enabled` | `true` | No | Whether the connection is active. |
| **Filtering** | | | |
| `inventory_filters` | *(none)* | No | Which objects are cataloged (`ACCEPT` or `REJECT`). See [Filtering](#filtering). |
| **Connection** | | | |
| `connection.path` | — | Yes | Folder containing the files written by the extractor. |
| `connection.synchronize.cmd` | *(empty)* | No | Command that runs the extractor. See [Extraction Modes](#extraction-modes). |
| `connection.synchronize.timeout` | `300` | No | Maximum duration of the command, in seconds. |

!!! note
    Unlike the SAP BW connector, this connector does not use `description_language`.

## Troubleshooting

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| `Missing required configuration key 'connection.path'` | `connection.path` is not set | Set it to the extractor output folder |
| `No Datasphere entity found` | The folder has no `Details` file, or the file lists no object | Check the command, and check that the extractor writes to `connection.path` |
| The synchronization fails while running the command | The extractor returned an error | Read the `bluetelligence_process_stdout` and `bluetelligence_process_stderr` log entries, then run the command by hand |
| The synchronization fails with `process_timeout` | The extraction takes longer than the timeout, or the extractor waits for input | Complete the first authentication by hand, or increase `connection.synchronize.timeout` |
| Spaces or objects are missing | The technical user has no access to the space, or the objects are not deployed | Grant access to the space, or deploy the objects |
| Deleted objects remain after a synchronization | Old files remain in the output folder, or the command is empty and the files were not refreshed | Refresh the files and remove outdated ones |
| A view has no lineage | The source is not an imported object type | See [Lineage](#lineage) |
