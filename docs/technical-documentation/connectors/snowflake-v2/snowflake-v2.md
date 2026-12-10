# Snowflake (V2) Connector Guide

The Snowflake (V2) connector, based on the Public Connector SDK, catalogs your Snowflake metadata, including tables, dynamic tables, table fields, views, and more, across one or more Snowflake accounts. It also enriches this metadata with lineage, data classification, and tags.

## Capability Overview

| Capability | Support |
| :--- | :--- |
| **Connection and Operations** | |
| Authentication (key pair and Programmatic Access Token) | :material-check-circle:{ .green } Supported |
| Multi-account | :material-check-circle:{ .green } Supported |
| Filtering (inventory, sampling, profiling) | :material-check-circle:{ .green } Supported |
| Extraction caching (fewer queries, faster refresh) | :material-check-circle:{ .green } Supported |
| **Objects and Metadata** | |
| Tables, dynamic tables, table fields, views | :material-check-circle:{ .green } Supported |
| Table primary and foreign keys | :material-check-circle:{ .green } Supported |
| Streams, tasks | :material-close-circle:{ .red } Not supported |
| AI / ML models | :material-close-circle:{ .red } Not supported |
| Stored procedures and user-defined functions (UDFs) | :material-close-circle:{ .red } Not supported |
| **Lineage** | |
| Views | :material-check-circle:{ .green } Supported (field-to-field¹) |
| Dynamic table definitions | :material-check-circle:{ .green } Supported (field-to-field¹) |
| Snowpipes | :material-check-circle:{ .green } Supported (file-to-table) |
| Query-history operations | :material-check-circle:{ .green } Supported (table-to-table) |
| **Classification and Governance** | |
| Data classification (privacy and semantic categories) | :material-check-circle:{ .green } Supported |
| User-defined tags | :material-check-circle:{ .green } Read-only (no write-back) |
| Masking and row-access policies | :material-close-circle:{ .red } Not supported |
| **Data** | |
| Data sampling | :material-check-circle:{ .green } Supported |
| Data profiling | :material-check-circle:{ .green } Supported |
| Data quality (Snowflake Data Metric Functions) | :material-check-circle:{ .green } Supported (**_Preview_**) |

<small>¹ For views and dynamic table definitions, lineage mapping is resolved at the **field-to-field** level using the object's SQL definition. If the statement cannot be fully parsed, the mapping falls back to the **table-to-table** level.</small>

## Prerequisites and Connection

### Prerequisites

Before creating the connection, make sure you have:

- A network route open between the scanner and Snowflake (**port 443**, outbound).
- A dedicated Snowflake **service role**. The privileges required for this role depend on the capabilities you enable, such as lineage, data classification, tags, and profiling. Core metadata requires only read access, while some capabilities require additional privileges. See [Required Privileges](#required-privileges) to grant only the permissions you need.
- Credentials for the Snowflake service user: a **key pair** or a **Programmatic Access Token (PAT)**. When using a PAT, the user must be covered by a network policy that allows the scanner's outbound IP addresses. See [Connecting to Snowflake](#connecting-to-snowflake).

### Supported Versions

- **Snowflake**: Cloud service (all current editions).
- **Scanner**: Each plugin release requires a minimum scanner version. For more information about the required version, see [Connector Downloads](../connectors-list.md).

### Installing the Plugin

The Snowflake connector is distributed as a plugin. Download it from [Connector Downloads](../connectors-list.md) and follow the instructions in [Installing and Configuring Connectors as a Plugin](../connectors-install-as-plugin.md).

!!! warning "Java 17 and Later"
    The Snowflake JDBC driver relies on an internal Java API. When using Java 17 or later, add the following option to the scanner command line (or to `conf/application.ini` on Linux):

    ```
    -J--add-opens=java.base/java.nio=ALL-UNNAMED
    ```

### Connecting to Snowflake

The connection is declared in a configuration file in the scanner's `/connections` folder. 

The JDBC URL **must** include the `db` parameter. The connector rejects a URL that does not include this parameter. 

A `role` and a `warehouse` are required to run queries. You can omit them from the URL if default values are defined for the user in Snowflake.

Snowflake does not allow password authentication for service users (`TYPE = SERVICE`).

Two authentication methods are supported:

- **Key pair authentication (recommended)**: Register the public key on the Snowflake user, then set `connection.private_key_path` to the PKCS#8 private key file and `connection.passphrase` if the key is encrypted. Nothing expires, nothing to rotate.
- **Programmatic Access Token (PAT)**: Generate a token on the Snowflake user and set it as `connection.password`. The service user must be covered by a network policy that allows the scanner's outbound IP addresses. PATs expire, so token rotation must be planned.

!!! tip "Credentials and Secrets"
    Credentials for a single account (`connection.*`) or per account (`<org>-<account>.*`) can be resolved from the scanner's **Secret Manager** instead of being stored in clear text in the configuration file. This is a scanner capability and supports both single-account and multi-account connections.

#### Single Account

=== "Key Pair (Recommended)"

    ```hocon
    connector_id = "snowflake-v2"
    connection.url              = "jdbc:snowflake://<org>-<account>.snowflakecomputing.com/?db=<DB>&role=<ROLE>&warehouse=<WH>"
    connection.username         = "<USERNAME>"
    connection.private_key_path = "/etc/keys/rsa_key.p8"
    connection.passphrase       = "<PASSPHRASE>"   # set to "" if the key is not encrypted
    ```

=== "Programmatic Access Token"

    ```hocon
    connector_id = "snowflake-v2"
    connection.url      = "jdbc:snowflake://<org>-<account>.snowflakecomputing.com/?db=<DB>&role=<ROLE>&warehouse=<WH>"
    connection.username = "<USERNAME>"
    connection.password = "<PAT>"
    ```

#### Multiple Accounts

The connector can inventory multiple Snowflake accounts. By default, it **auto-discovers** every account in the organization (requires access to `SNOWFLAKE.ORGANIZATION_USAGE.ACCOUNTS`). To restrict the scope, list the accounts explicitly:

```hocon
multi_account.list = ["<org>-<account1>", "<org>-<account2>"]
```

**Credentials are per account.** A key pair is registered on a user within a specific account, and a PAT is valid only for the account that issued it. Credentials cannot be shared across accounts, so each account requires its own credentials. Declare them by prefixing any connection parameter with the account identifier:

- `"<org>-<account>.url"`
- `"<org>-<account>.username"`
- `"<org>-<account>.private_key_path"`
- `"<org>-<account>.passphrase"`
- `"<org>-<account>.password"`

If a parameter is not defined for a specific account, the connector falls back to the corresponding `connection.*` value. This is how the account specified in `connection.url` gets its credentials. All other accounts must have their own credentials.

!!! note
    A `connection.url` value at the connection level is **always required**. It initializes the primary connection used to list the accounts, even when each account defines its own URL.

!!! note "PAT Constraints Apply per Account"
    Each account has its own PAT that must be rotated before it expires, and each service user must be covered by a network policy in its own account that allows the scanner's outbound IP addresses.

=== "Key Pair (per Account)"

    ```hocon
    connector_id = "snowflake-v2"

    connection.url = "jdbc:snowflake://<org>-<account1>.snowflakecomputing.com/?db=<DB>&role=<ROLE>&warehouse=<WH>"

    multi_account.list = ["<org>-<account1>", "<org>-<account2>"]

    <org>-<account1>.username         = "<USERNAME_1>"
    <org>-<account1>.private_key_path = "/etc/keys/account1.p8"
    <org>-<account1>.passphrase       = "<PASSPHRASE_1>"

    <org>-<account2>.url              = "jdbc:snowflake://<org>-<account2>.snowflakecomputing.com/?db=<DB>&role=<ROLE>&warehouse=<WH>"
    <org>-<account2>.username         = "<USERNAME_2>"
    <org>-<account2>.private_key_path = "/etc/keys/account2.p8"
    <org>-<account2>.passphrase       = "<PASSPHRASE_2>"
    ```

=== "Programmatic Access Token (per Account)"

    ```hocon
    connector_id = "snowflake-v2"

    connection.url = "jdbc:snowflake://<org>-<account1>.snowflakecomputing.com/?db=<DB>&role=<ROLE>&warehouse=<WH>"

    multi_account.list = ["<org>-<account1>", "<org>-<account2>"]

    <org>-<account1>.username = "<USERNAME_1>"
    <org>-<account1>.password = "<PAT_1>"

    <org>-<account2>.url      = "jdbc:snowflake://<org>-<account2>.snowflakecomputing.com/?db=<DB>&role=<ROLE>&warehouse=<WH>"
    <org>-<account2>.username = "<USERNAME_2>"
    <org>-<account2>.password = "<PAT_2>"
    ```

!!! note
    Account identifiers must use the `<organization>-<account>` format. Classic single-part identifiers are ignored with a warning.

## Detailed Capabilities and Configuration

For the full list of properties and defaults, see the [Configuration Reference](#configuration-reference).

!!! note
    Features marked :material-cash-multiple:{ .amber } run queries that use **Snowflake warehouse compute** (for example, data scans or `ACCOUNT_USAGE` reads). The actual cost depends on warehouse size, data volume, and extraction frequency. Size warehouses and schedule extractions accordingly.

### Connection and Operations

#### Authentication

Key pair and Programmatic Access Token authentication are configured when declaring the connection. For more information, see [Connecting to Snowflake](#connecting-to-snowflake).

#### Multi-Account

> **Config:** `multi_account.list`

Each Snowflake account is cataloged as a **separate data source**, and every object is attributed to its account. Accounts are either **auto-discovered** from the organization or listed explicitly. For more information, see [Multiple Accounts](#multiple-accounts).

#### Filtering

> **Config:** `inventory_filters`, `sampling_filters`, `profiling_filters`

Filters restrict each stage to the objects you want to process, following the [Universal Filters](../../scanners/universal-filters.md) syntax:

- **`inventory_filters`**: Which objects are cataloged.
- **`sampling_filters`**: Which objects data sampling runs on.
- **`profiling_filters`**: Which objects data profiling runs on.

Rules match Snowflake objects on `account`, `catalog` (Snowflake database), `schema`, and `table`.

#### Extraction Caching

> **Config:** `cache.*` · **Default:** off

Reduces the number of queries sent to Snowflake during extraction. Instead of querying each table individually, the connector runs a few per-database queries and reuses the results for the cache validity period. This speeds up refreshes and reduces warehouse load, especially for databases with many tables.

### Objects and Metadata

The connector maps Snowflake objects to catalog objects as follows:

| Snowflake Object | Imported into the Platform as |
| :--- | :--- |
| Table, dynamic table, view | **Dataset** |
| Table column | **Field** |
| View, dynamic-table definition, Snowpipe, query-history operation | **Data process** (see [Lineage](#lineage)) |
| User-defined tags | Properties on the dataset (table, view, dynamic table) and its fields |
| Privacy and Semantic categories (data classification) | Field properties |

**Dataset** — A table, dynamic table, or view:

- **Name and description** — From the source comment.
- **Location** — Account, catalog (database), schema, and table name.
- **Type** — The Snowflake table type (for example, `BASE TABLE` or `VIEW`) and whether it is a dynamic table.
- **Primary key** — Which of its fields form the primary key.
- **Foreign keys** — Links from its fields to fields in other datasets.
- **User-defined tags** — When enabled.

**Field** — A table column:

- **Name and description** — From the source comment.
- **Type** — Mapped data type and native Snowflake type.
- **Position** — The column index.
- **Classification** — *Privacy Category* and *Semantic Category*, when data classification is enabled.
- **User-defined tags** — When enabled.

#### Identification Keys

Each catalog object carries an **identification key** generated by the connector. For more information, see [Identification Keys](../../../features-applications/studio/stewardship/identification-keys.md).

| Object | Identification Key | Components |
| :--- | :--- | :--- |
| Dataset | `catalog/schema/table` | **catalog**: Snowflake database <br/>**schema**: schema <br/>**table**: table, view, or dynamic table name |
| Field | `catalog/schema/table/field_key` | …plus **field_key**: column name |
| Data process (query-history lineage) | `type/hash` | **type**: operation type <br/>**hash**: hash of the access-history entry |
| Data process (Snowpipe lineage) | `catalog/schema/pipe` | **catalog**: Snowflake database <br/>**schema**: schema <br/>**pipe**: Snowpipe name |

### Lineage

Lineage is materialized as **Data processes** that link input and output assets (*input → Data process → output*). Each lineage feature produces a specific type of data process.

#### Views

> **Config:** `lineage.view.enabled` · **Default:** on

Source tables → **view** → the view.

The lineage mapping is resolved at the **field-to-field** level from the object's SQL definition. If the SQL statement cannot be fully parsed, lineage falls back to the dataset level.

#### Dynamic Table Definitions

> **Config:** `lineage.dynamic_table.enabled` · **Default:** on

Source tables → **dynamic table definition** → the dynamic table.

The lineage mapping is resolved at the **field-to-field** level from the object's SQL definition. If the SQL statement cannot be fully parsed, lineage falls back to the dataset level.

#### Snowpipes

> **Config:** `lineage.pipe.enabled` · **Default:** off · :material-lock:{ .amber } [Required Privileges](#required-privileges)

Ingested source files (from a cloud stage) → **Snowpipe** → the target table. 

A data process is created for each Snowpipe that loads data into a table.

#### Query-History Operations

> **Config:** `lineage.history.enabled`, `lineage.history.period`, `lineage.history.warehouse` · **Default:** off · :material-lock:{ .amber } [Required Privileges](#required-privileges) · :material-cash-multiple:{ .amber } Warehouse compute

Input tables → **operation** (`INSERT`, `MERGE`, `UPDATE`, `CREATE TABLE AS SELECT`) → output tables, reconstructed from query history.

- `lineage.history.period` — Number of days of history to analyze (default: `2`).
- `lineage.history.warehouse` — Restrict analysis to a specific warehouse (optional).

!!! note
    Only the operations listed above are reconstructed. Manual `COPY INTO` statements outside Snowpipe are not captured as lineage.

### Classification and Governance

#### Data Classification

> **Config:** `data_classification.enabled` · **Default:** off · :material-lock:{ .amber } [Required Privileges](#required-privileges)

Retrieves Snowflake's **Privacy Category** and **Semantic Category** values and attaches them to the corresponding fields.

#### User-Defined Tags

> **Config:** `user_defined_tags.enabled` · **Default:** off

Retrieves user-defined Snowflake tags from tables, dynamic tables, views, and table columns.

**Read-only**: The connector never writes tags back to Snowflake.

### Data

#### Data Profiling

:material-cash-multiple:{ .amber } Warehouse compute · :material-lock:{ .amber } [Required Privileges](#required-privileges)

Statistical profiles per field. The connector draws a random sample (`COUNT(*)` and `TABLESAMPLE`) sized to the requested row count and computes profile statistics from that sample. For more information, see [Data Profiling](../../../features-applications/cross-application-features/data-profiling.md).

#### Data Sampling

:material-cash-multiple:{ .amber } Warehouse compute · :material-lock:{ .amber } [Required Privileges](#required-privileges)

Exposes a preview of field values retrieved on demand from the sampled table. For more information, see [Data Sampling](../../../features-applications/cross-application-features/data-sampling.md).

#### Data Quality (_Preview_)

!!! warning "Preview" 
    Data Quality support for Snowflake **Data Metric Functions** is a preview capability.

> **Config:** `import_observability_metrics.enabled` · **Default:** off · :material-cash-multiple:{ .amber } Warehouse compute · :material-lock:{ .amber } [Required Privileges](#required-privileges)

Imports the results of Snowflake **Data Metric Functions** as data quality checks on the dataset and displays them on its **Data Quality** tab:

- **Expectations**: One check per expectation, carrying its latest measurement. A violated expectation is reported as **Error**. A grouped expectation produces one check per group value, up to a maximum of 100 grouped checks per dataset.
- **Anomaly detection**: One check per monitored metric. A detected anomaly is reported as **Warning**.

A measurement Snowflake has not evaluated is never reported as a success. It takes the same status as a failure of its kind.

Collection runs as a scheduled scanner job (`automation.collect-data-observability`, see [Process Configuration](../../scanners/scanner-setup.md#process-configuration-optional)), separately from metadata extraction, and covers all datasets in the connection. 

When an expectation is removed from Snowflake, it stops being reported after a delay of up to 30 minutes.

## Required Privileges

The connector is **read-only** and never modifies Snowflake objects. Grant only the privileges required by the features you enable. 

The following table maps each capability to the Snowflake objects it reads and the required privileges.

| Capability | Snowflake Objects Queried | Required Privileges |
| :--- | :--- | :--- |
| Core metadata (tables, views, columns) | `INFORMATION_SCHEMA.DATABASES`, `TABLES`, `COLUMNS` | `USAGE` on the database and schemas, and access to the objects. |
| Primary and foreign keys | `SHOW PRIMARY KEYS`, `SHOW IMPORTED KEYS` | Access to the tables. |
| View lineage | `SHOW VIEWS` (view definition); `INFORMATION_SCHEMA.VIEWS` when caching is enabled | `SELECT` on the views. For secure views, the owner role or `SNOWFLAKE.OBJECT_VIEWER` is required. |
| Dynamic table definition lineage | `GET_DDL('DYNAMIC_TABLE', …)` | `SELECT` on the dynamic tables. |
| Snowpipe lineage | `SNOWFLAKE.ACCOUNT_USAGE.PIPES`; `INFORMATION_SCHEMA.COPY_HISTORY()` (last 14 days) | `IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE` and `MONITOR` on each pipe. |
| Query-history operation lineage | `SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY`, `QUERY_HISTORY` | `IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE`. Requires Snowflake **Enterprise Edition**. |
| Data classification | `SNOWFLAKE.ACCOUNT_USAGE.TAG_REFERENCES` | `IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE`. |
| User-defined tags | `INFORMATION_SCHEMA.TAG_REFERENCES()` / `TAG_REFERENCES_ALL_COLUMNS()`, `SHOW TAGS IN ACCOUNT` | Access to the tagged objects (same privileges as core metadata). |
| Data sampling and profiling | Table data (`SELECT … FROM <table>`) | `SELECT` on the targeted tables. |
| Data quality (DMF results) (**_Preview_**) | `SNOWFLAKE.LOCAL.DATA_QUALITY_MONITORING_*` views, `SNOWFLAKE.ACCOUNT_USAGE.DATA_METRIC_FUNCTION_EXPECTATIONS` | `SNOWFLAKE.DATA_QUALITY_MONITORING_VIEWER` application role for the `SNOWFLAKE.LOCAL` views; `SNOWFLAKE.USAGE_VIEWER` or `SNOWFLAKE.GOVERNANCE_VIEWER` database role for `ACCOUNT_USAGE`. Requires Snowflake **Enterprise Edition**. |
| Multi-account auto-discovery | `SNOWFLAKE.ORGANIZATION_USAGE.ACCOUNTS` | `SNOWFLAKE.ORGANIZATION_ACCOUNTS_VIEWER` database role (granted by an `ORGADMIN`). |

!!! note
    Granting `SELECT` allows the connector to read object **definitions and structure** required for view and dynamic-table lineage. Actual **table data** is read only when data sampling or profiling is enabled.

Example grants for a dedicated role (adapt names, then validate against your policy):

```sql
-- 1. Service role & warehouse
CREATE ROLE IF NOT EXISTS SCANNER;
GRANT USAGE ON WAREHOUSE <WH> TO ROLE SCANNER;

-- 2. Metadata + view / dynamic-table lineage
--    SELECT (not REFERENCES) is required to read view & dynamic-table definitions
GRANT USAGE ON DATABASE <DB> TO ROLE SCANNER;
GRANT USAGE ON ALL SCHEMAS IN DATABASE <DB> TO ROLE SCANNER;
GRANT SELECT ON ALL TABLES IN DATABASE <DB> TO ROLE SCANNER;
GRANT SELECT ON ALL VIEWS IN DATABASE <DB> TO ROLE SCANNER;
GRANT SELECT ON ALL DYNAMIC TABLES IN DATABASE <DB> TO ROLE SCANNER;
-- Secure views: definition is visible only to the owning role or via SNOWFLAKE.OBJECT_VIEWER

-- 3. Account-level features (query history, Snowpipe, data classification)
GRANT IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE TO ROLE SCANNER;
GRANT MONITOR ON PIPE <PIPE_NAME> TO ROLE SCANNER;   -- per Snowpipe
-- Query-history lineage uses ACCESS_HISTORY -> requires Snowflake Enterprise Edition

-- 4. User-defined tags: covered by the object access granted above (no extra privilege needed).
--    Note: SHOW TAGS lists only the tag definitions the role can access.

-- 5. Multi-account auto-discovery (run by an ORGADMIN)
GRANT DATABASE ROLE SNOWFLAKE.ORGANIZATION_ACCOUNTS_VIEWER TO ROLE SCANNER;

-- 6. Data quality (Snowflake Data Metric Functions)
GRANT APPLICATION ROLE SNOWFLAKE.DATA_QUALITY_MONITORING_VIEWER TO ROLE SCANNER;
GRANT DATABASE ROLE SNOWFLAKE.GOVERNANCE_VIEWER TO ROLE SCANNER;

-- Optional: automatically cover objects created later
GRANT SELECT ON FUTURE TABLES         IN DATABASE <DB> TO ROLE SCANNER;
GRANT SELECT ON FUTURE VIEWS          IN DATABASE <DB> TO ROLE SCANNER;
GRANT SELECT ON FUTURE DYNAMIC TABLES IN DATABASE <DB> TO ROLE SCANNER;
```

## Configuration Reference

The following table lists the properties available in a Snowflake connection file.

!!! note
    A configuration file template is available in [this repository](https://github.com/zeenea/connector-conf-templates/tree/main/templates).

| Property | Default | Required | Description |
| :--- | :--- | :--- | :--- |
| **General** | | | |
| `name` | — | Yes | Display name shown to catalog users. |
| `code` | — | Yes | Unique connection identifier. Do not change after registration. |
| `connector_id` | — | Yes | Connector type. Must be `snowflake-v2`. |
| `enabled` | `true` | No | Whether the connection is active. |
| **Connection** | | | |
| `connection.url` | — | Yes | JDBC URL. The `db` is required. `role` and `warehouse` are required unless the user has defaults. |
| `connection.username` | — | Yes | Snowflake username. |
| `connection.password` | — | Conditional | Programmatic Access Token (PAT). Not required with key pair authentication. |
| `connection.private_key_path` | — | Conditional | Full path to the PKCS#8 private key file, for example `rsa_key.p8`. Not required with PAT authentication. |
| `connection.passphrase` | — | Conditional | Passphrase protecting the private key. Set to "" if the key is not encrypted. |
| **Multi-Account** | | | |
| `multi_account.list` | *(auto-discovery)* | No | List of `<org>-<account>` identifiers (for example, `["myorg-account1", "myorg-account2"]`). If unset, accounts are discovered automatically. See [Multiple Accounts](#multiple-accounts). |
| `<org>-<account>.*` | *(falls back to `connection.*`)* | No | Per-account `url`, `username`, `password`, `private_key_path`, and `passphrase`. Required for every account other than the one declared in `connection.*`. |
| **Filtering** | | | |
| `inventory_filters` | *(none)* | No | Which objects are cataloged (`ACCEPT` / `REJECT`). See [Filtering](#filtering). |
| `sampling_filters` | *(none)* | No | Which objects data sampling runs on. See [Filtering](#filtering). |
| `profiling_filters` | *(none)* | No | Which objects data profiling runs on, with optional overrides. See [Filtering](#filtering). |
| **Lineage** | | | |
| `lineage.view.enabled` | `true` | No | View lineage. See [Views](#views). |
| `lineage.dynamic_table.enabled` | `true` | No | Dynamic table lineage. See [Dynamic Table Definitions](#dynamic-table-definitions). |
| `lineage.pipe.enabled` | `false` | No | Snowpipe lineage. See [Snowpipes](#snowpipes). |
| `lineage.history.enabled` | `false` | No | Query-history lineage. See [Query-History Operations](#query-history-operations). |
| `lineage.history.period` | `2` | No | Number of days of history to analyze. |
| `lineage.history.warehouse` | *(none)* | No | Restrict history analysis to a specific warehouse. |
| **Classification and Tags** | | | |
| `data_classification.enabled` | `false` | No | Privacy and semantic categories. See [Data Classification](#data-classification). |
| `user_defined_tags.enabled` | `false` | No | User-defined tags (read-only). See [User-Defined Tags](#user-defined-tags). |
| **Data Quality _(Preview)_** | | | |
| `import_observability_metrics.enabled` | `false` | No | Enables data quality collection for every dataset in the connection. Read by the scanner, which runs it as a scheduled job. See [Data Quality](#data-quality-preview). |
| **Extraction Caching** | | | |
| `cache.enabled` | `false` | No | Enable extraction caching. See [Extraction Caching](#extraction-caching). |
| `cache.folder` | *(in-memory)* | No | Directory where cache files are stored. In-memory if unset. |
| `cache.ttl` | `PT12H` | No | Cache validity period (ISO-8601 duration). |

## Troubleshooting

| Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| The connection is rejected at startup with an authentication error. | Password authentication is no longer supported for service users. | Switch to key pair authentication or to a PAT set as `connection.password`. See [Connecting to Snowflake](#connecting-to-snowflake). |
| The connection is rejected before any objects are cataloged. | The JDBC URL does not include the `db` parameter. | Add `db=<DB>` to `connection.url`. See [Connecting to Snowflake](#connecting-to-snowflake). |
| Databases, schemas, or tables are missing from the inventory, with no error reported. | Snowflake returns only the objects visible to the service role. | Grant `USAGE` on the database and schemas, including `FUTURE` grants for new objects. See [Required Privileges](#required-privileges). |
| Views or dynamic tables are cataloged, but lineage is missing or remains at table level. | `SELECT` is not granted on the object or the role cannot read the secure view. SQL that cannot be fully parsed also falls back to table level (expected). | Grant `SELECT` on views and dynamic tables, and grant `SNOWFLAKE.OBJECT_VIEWER` for secure views. See [Required Privileges](#required-privileges). |
| `lineage.history.enabled = true`, but no operation is created. | The Snowflake account is not Enterprise Edition, `IMPORTED PRIVILEGES` is not granted, or `lineage.history.period` is too short (default: `2` days). | Verify the Snowflake edition, grant `IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE`, and increase the history period if necessary. See [Query-History Operations](#query-history-operations). |
| The **Data quality** tab shows an error instead of data quality checks. | The role cannot read the data quality monitoring views, or the Snowflake account is not Enterprise Edition. | Grant `SNOWFLAKE.DATA_QUALITY_MONITORING_VIEWER` and `SNOWFLAKE.GOVERNANCE_VIEWER` (or `USAGE_VIEWER`), and verify the Snowflake edition. See [Required Privileges](#required-privileges). |
| Only one account is cataloged although several are expected. | `ORGANIZATION_ACCOUNTS_VIEWER` is missing, account identifiers are not in the `<org>-<account>` format, or an account does not have its own credentials. The fallback to `connection.*` is not valid on another account. | Correct the account identifiers, declare per-account credentials, or list the accounts explicitly in `multi_account.list`. See [Multiple Accounts](#multiple-accounts). |
