# Google Dataplex (V2) Connector Guide

The Google Dataplex (V2) connector, based on the Public Connector SDK, catalogs the BigQuery tables described in **Dataplex Universal
Catalog** — tables, external tables, views and their fields — and enriches them with lineage
read from the Google Cloud Data Lineage API and from the SQL of the views, across one or several
Google Cloud projects.

## Capability overview

| Capability | Support |
| :--- | :--- |
| **Connection & operations** | |
| Authentication (service account JSON key) | :material-check-circle:{ .green } Supported |
| Multi-project (explicit list) | :material-check-circle:{ .green } Supported — no auto-discovery |
| Multi-location | :material-close-circle:{ .red } Not supported — one location per connection |
| Filtering (inventory) | :material-check-circle:{ .green } Supported |
| **Objects & metadata** | |
| BigQuery table entries (tables, external tables, views) and their fields | :material-check-circle:{ .green } Supported |
| Other Dataplex entries (Cloud Storage, custom entry types…) | :material-close-circle:{ .red } Not supported |
| Technical properties (e.g. table type) | :material-check-circle:{ .green } Supported |
| Primary & foreign keys | :material-close-circle:{ .red } Not supported |
| Nested & repeated columns | :material-close-circle:{ .red } Not supported — imported as a single field |
| **Lineage** | |
| Table transformation jobs | :material-check-circle:{ .green } Supported — table-to-table, and field-to-field with `data_lineage_streaming`¹ |
| Copy jobs | :material-check-circle:{ .green } Supported — table-to-table |
| Views & materialized views | :material-check-circle:{ .green } Supported — field-to-field² |
| Jobs run in another project | :material-check-circle:{ .green } Supported with `data_lineage_api` and `data_lineage_streaming` — not with `process_crawl` |
| Load jobs from Cloud Storage | :material-close-circle:{ .red } Not supported |
| **Classification & governance** | |
| BigQuery labels | :material-close-circle:{ .red } Not supported |
| Policy tags & column-level security | :material-close-circle:{ .red } Not supported |
| **Data** | |
| Data sampling | :material-close-circle:{ .red } Not supported |
| Data profiling | :material-close-circle:{ .red } Not supported |

<small>¹ Field links are inferred by the connector from the Data Lineage API — see
[Lineage](#lineage).<br>
² View and materialized-view definition SQL is read from BigQuery and parsed by the platform down
to the column level, except for views written in legacy SQL. It requires a BigQuery permission — see
[Views & materialized views](#views-materialized-views).</small>

## Prerequisites & connection

### Prerequisites

Before creating the connection, make sure you have:

- A network route open between the scanner and the Google Cloud APIs (**port 443**, outbound,
  to `*.googleapis.com` — gRPC for Dataplex and the Data Lineage API, HTTPS for BigQuery and the
  authentication token). An outbound proxy can be declared in the connection.
- The **Dataplex API** enabled on each scanned project, and the **Data Lineage API** enabled,
  which every lineage strategy reads — a disabled API is refused regardless of the IAM roles
  granted. The **BigQuery API** must be enabled too, to read the SQL of views.
- A dedicated Google Cloud **service account**. The permissions to grant it **depend on the
  lineage strategy** you choose. See [Required privileges](#required-privileges).

### Supported versions

- **Dataplex Universal Catalog** — cloud service.
- **Scanner** — each plugin release requires a minimum scanner version. See the plugin's entry
  in [Zeenea Connector Downloads](./zeenea-connectors-list.md) for the exact version.

### Installing the plugin

The Google Dataplex connector ships in the **Google Cloud V2** plugin, together with the
BigQuery connector. Download it from [Zeenea Connector Downloads](./zeenea-connectors-list.md)
and follow
[Installing and Configuring Connectors as a Plugin](./zeenea-connectors-install-as-plugin.md).

### Connecting to Dataplex

The connection is declared in a configuration file in the scanner's `/connections` folder.
Authentication uses a **service account JSON key**, provided in the `connection.json_key`
property either as a file reference or inline. The scope — projects and location — is
mandatory.

!!! tip "Credentials & secrets"
    Prefer the file reference in production. The key can also be resolved from the scanner's
    **Secret Manager** instead of being stored in clear text in the configuration file — a
    scanner capability, which requires a scanner 73 or later.

!!! warning
    The value must be a `file:` URL or inline JSON. A bare path such as
    `/etc/keys/dataplex-scanner.json`, or a blank value, is read as JSON content and fails with
    `Error loading JsonKey`; a `file:` URL that cannot be read fails with `Invalid file: …`.

=== "Key file"

    ```hocon
    connector_id = "google-dataplex-v2"

    connection {
      # Absolute path of the JSON key file, as a file: URL
      json_key = "file:///etc/keys/dataplex-scanner.json"
    }

    scope {
      project_id = "<PROJECT_ID_1>,<PROJECT_ID_2>"
      location_id = "<LOCATION_ID>"
    }
    ```

=== "Inline JSON key"

    ```hocon
    connector_id = "google-dataplex-v2"

    connection {
      # Service account credentials (JSON content)
      json_key = """<SERVICE_ACCOUNT_JSON_KEY>"""
    }

    scope {
      project_id = "<PROJECT_ID_1>,<PROJECT_ID_2>"
      location_id = "<LOCATION_ID>"
    }
    ```

A missing or empty `scope.project_id` or `scope.location_id`, or a `scope.project_id` holding only
commas or spaces, fails the connection creation with
`location_id and project_id parameters are mandatory`.

!!! note
    `connection.project_id` and `connection.billing_project_id`, read by the BigQuery
    connector, are ignored by this connector: the scope is set by `scope.project_id` only.

## Detailed capabilities & configuration

For the full list of properties and defaults, see the [Configuration reference](#configuration-reference).

!!! note
    The connector runs **no BigQuery query job**: it only reads the Dataplex catalog, the Data
    Lineage API and, for views, their definition in BigQuery. It never reads table data.

### Connection & operations

#### Authentication

Service-account authentication is configured when declaring the connection — see
[Connecting to Dataplex](#connecting-to-dataplex).

#### Projects & location

> **Config:** `scope.project_id`, `scope.location_id` · **Default:** none, both are required

`scope.project_id` is a comma-separated list of Google Cloud projects; there is no
auto-discovery. `scope.location_id` is **a single location**, the region where Dataplex holds
the entries — for BigQuery tables, the region of their BigQuery dataset, such as
`europe-west1`. A list of locations is not supported: to catalog several locations, declare one
connection per location.

For each project, the connector lists every entry group of that location, then every entry of
each group. A project or an entry group that cannot be read is logged and skipped; the other
projects and groups are still cataloged.

All projects of a connection share a **single data source** in the catalog: the project is part
of the object's identification key, not of the data source.

#### Filtering

> **Config:** `inventory_filters`

Filters restrict which objects are cataloged, following the
[Universal filters](../../technical-documentation/scanners/zeenea-universal-filters.md) syntax. They are applied by the
scanner to the objects the connector inventories.

Rules match on `entry_group` (for instance `@bigquery`), `project`, `dataset` (the BigQuery
dataset, i.e. the container) and `table`. The key falls back to the legacy `filters` key, with
the same syntax, when it is absent.

```hocon
inventory_filters = [
  {
    id = "accept_sales_dataset"
    action = ACCEPT
    rules {
      dataset = "sales"
    }
  },
  {
    id = "default_reject"
    action = REJECT
  }
]
```

#### API quotas

> **Config:** `quota.reads_per_minute`, `quota.max_retries`, `quota.timeout_minutes` ·
> **Default:** `400`, `10`, `10`

The connector caps its own read rate: each page of a listing call and each lineage call takes a
slot of `quota.reads_per_minute`. When Google answers `RESOURCE_EXHAUSTED`, the call is retried
up to `quota.max_retries` times; a call that waits longer than `quota.timeout_minutes` for a slot
fails. Reading a single entry, or the SQL of a view, at extraction is not counted.

!!! note
    The cap is counted **per connection**: several connections on the same project can together
    exceed it. `quota.searches_per_user_per_minute` is accepted but has no effect.

!!! warning
    Earlier versions of this page named these properties `quota.read_per_minute`,
    `quota.search_per_user_per_minute`, `quota.timeout_minute` and `quota.max_retry`. The
    connector does not read those names: the defaults apply.

### Objects & metadata

The connector catalogs only the Dataplex entries that describe a **BigQuery table**, whatever
their entry group — the `@bigquery` system group as well as custom groups. Every other entry —
Cloud Storage objects, custom entry types — and the default entry Dataplex creates for each group
(`{entryGroupId}_entry`) are skipped. Dataplex also keeps one entry for each BigQuery dataset,
describing the dataset as a container: that entry is skipped, and the tables inside it are
cataloged.

| Dataplex object | Imported into the platform as |
| :--- | :--- |
| BigQuery table entry (table, external table, view) | **Dataset** |
| Column of the entry's schema aspect | **Field** |
| View / materialized-view definition, lineage link read from the Data Lineage API | **Data process** (see [Lineage](#lineage)) |

!!! warning "BigQuery *dataset* vs platform *Dataset*"
    A BigQuery **dataset** is a container — the equivalent of a schema — and is not cataloged as
    an object of its own: it appears as a component of the identification key of the tables it
    holds. A **Dataset** in the platform is a table, external table or view.

**Dataset** — a BigQuery table entry:

- **Name & description** — the table name, and the description of the entry source
- **Project Id** and **Entry Project** — the Google Cloud project of the table
- **Location Id** — the location of the entry source, such as `europe-west1`
- **Entry Group**, **Entry Dataset**, **Entry Table** — the entry group, BigQuery dataset and
  table name
- **Created At**, **Updated At** — the creation and update times of the Dataplex entry
- **Type** — the BigQuery table type, from the entry's BigQuery table aspect (`TABLE`,
  `EXTERNAL_TABLE`…) or, for views, from its BigQuery view aspect (`VIEW`…)

!!! note
    The properties *Entry Id*, *Format*, *Data Path*, *Catalog Entry* and *Source System* are
    declared in the catalog but never filled.

**Field** — a column of the entry's schema aspect:

- **Name & description** — a blank description is not imported
- **Type** — the native type as reported by Dataplex (`STRING`, `INTEGER`, `FLOAT`,
  `RECORD`…), and the mapped data type. A native type the connector does not know is cataloged
  with an unknown type, the native type being kept.
- **Position** — the column index
- **Nullability** — a column is nullable only when its mode is `NULLABLE`; `REQUIRED` and
  `REPEATED` columns are reported as not nullable

!!! note
    Only top-level columns are cataloged: a `RECORD` column is imported as a single field of
    type *Struct*, without its sub-fields, and a `REPEATED` column is imported as a single field
    that is not flagged as multivalued. A column missing its name, type or mode is skipped.

!!! note
    Extraction is best-effort: an entry that cannot be read is logged and not imported, and the
    other entries are still imported. A schema that cannot be read yields a dataset without
    fields.

!!! warning "Custom entry groups in another project"
    At extraction, the connector reads each entry back from the project of its BigQuery table.
    An entry of a custom entry group stored in a different project than its table is
    inventoried, but cannot be read back and is not imported.

#### Identification keys

Each catalog object carries an **identification key**, built by the connector.
See [Identification keys](../../features-applications/studio/stewardship/zeenea-identification-keys.md).

| Object | Identification key | Components |
| :--- | :--- | :--- |
| Data source | `type` | **type**: always `dataplex` — a single data source, named `Dataplex`, whatever the number of projects |
| Dataset | `entry_group/project/dataset/table` | **entry_group**: Dataplex entry group, such as `@bigquery` · **project**: Google Cloud project of the table · **dataset**: BigQuery dataset · **table**: table or view name |
| Field | `entry_group/project/dataset/table/field_key` | …plus **field_key**: column name |

!!! note
    The entry group is part of the key: the same BigQuery table described in two entry groups is
    cataloged twice. The keys differ from those of the BigQuery connector, so a table
    cataloged by both connectors appears as two datasets.

### Lineage

Lineage is materialized as **Data processes** that link input and output assets
(*input → Data process → output*).

The lineage of views comes from [their SQL](#views-materialized-views), whatever the strategy. The
lineage of tables is read from the **Google Cloud Data Lineage API**, through one of three
strategies, selected with `lineage.strategy`:

| Strategy | Level | When to use | How it reads | Jobs run in another project |
| :--- | :--- | :--- | :--- | :--- |
| **`data_lineage_api`** *(default)* | Table-to-table | Table-level lineage, whatever the number of lineage processes, including lineage written by jobs run in another project | One `searchLinks` search per table | Read, with permission on that project |
| **`data_lineage_streaming`** | Table-to-table and **field-to-field** | When you need field-to-field lineage; one call per table, like `data_lineage_api` | One `SearchLineageStreaming` call per table | Read, with permission on that project |
| **`process_crawl`** | Table-to-table | Only to keep reading lineage the way earlier connector versions did. It reads less than `data_lineage_api` (last run of each process, table's own project only), so it can miss links, and it slows down as the number of lineage processes grows | For each table: every lineage process of the table's project, the **last run** of each, and that run's events | Not read |

The value is case-insensitive. Any other value fails the connection creation with
`Invalid lineage.strategy value: '…'`.

!!! note "Changes since version 2.1.0"
    - `search_links` is renamed `data_lineage_api`. `search_links` is no longer accepted:
      replace it with `data_lineage_api` before upgrading.
    - The default is now `data_lineage_api` instead of `process_crawl`. A connection without
      `lineage.strategy` switches strategy on upgrade: set `process_crawl` to keep the previous
      behavior.

Every strategy reads lineage at the location of the entry — falling back to
`scope.location_id` when the entry has none — and drops a link whose source is the table itself.

#### Table transformation jobs

> **Config:** `lineage.strategy` · **Default:** `data_lineage_api` ·
> :material-lock:{ .amber } [Required privileges](#required-privileges)

Source tables → **operation** → output table, for the statements that write into a table.

**`data_lineage_api`** searches the links whose target is the table, one search per table. It reads
the links of every run within the retention window, including those of jobs run in another
project, provided the service account can read that project.

**`data_lineage_streaming`** reads the source tables and the column links of the table in one
call per table.

!!! warning "Field links are inferred"
    The API does not say whether a column link is a computation or merely a filter, grouping or
    join key, so the connector infers which ones to declare: a link from a column that feeds
    several output columns only as a filter, grouping or join key is not declared. The inference
    can keep a spurious link, or drop a genuine one. Source tables are always declared, so
    table-level lineage is unaffected.

With `data_lineage_streaming`:

- A column link is declared only when it names exactly one source column and one output
  column: columns inside a `RECORD` get no column lineage.
- The API returns column names in lowercase; output columns are matched to the table schema
  ignoring case, and a column absent from the schema is ignored.
- Column links are declared only when the table has at least one source table.

**`process_crawl`** reads the whole lineage of the table's project — every process, then the last
run and the events of each — and keeps the links whose target is the table. The scanner extracts
tables one at a time, so this read is **repeated for every table**: the number of API calls grows
with the number of tables times the number of lineage processes of their project.

- Only the **last run** of each process is read: lineage recorded only by an earlier run is
  missing.
- Processes are listed only in the table's own project: lineage written by a job that ran in
  another project is **missing**, whatever the permissions granted.
- The read is best-effort: a process whose runs or events cannot be read is skipped, with one
  warning per read; the table then gets the lineage read so far.

#### Copy jobs

Source table → **copy** → destination table, at **table-to-table** level. Reported natively by
the Data Lineage API, with every strategy — nothing to enable. Copy jobs are read like
[table transformation jobs](#table-transformation-jobs), with the same limits per strategy.

#### Views & materialized views

> :material-lock:{ .amber } [Required privileges](#required-privileges)

Source tables → **view definition** → the view. Always on, not configurable. The connector reads
the definition SQL from BigQuery, and the platform parses it down to the **field-to-field** level.
The definition does not expire: a view keeps its lineage whatever its age, unlike the links of the
Data Lineage API. The lineage strategy is not called for a view whose SQL was read, so the edge is
never declared twice.

When the SQL cannot be read, a warning is logged and the view gets lineage like a table, from the
configured strategy: only if the Data Lineage API recorded, within its retention window, the job
that created the view. The same applies in two cases:

- **Legacy SQL**: the platform cannot parse views written in BigQuery legacy SQL, so their SQL is
  not used. The connector logs `google_dataplex_view_query_legacy_sql` for each of them.
- **BigQuery unreachable**: after 3 connection failures in a row, the connector stops reading the
  SQL of views until the scanner reopens the connection, and logs
  `google_dataplex_view_query_unreachable`.

!!! warning "Import the source tables before their views"
    The source tables of a view are matched when the view is imported. A view imported before its
    source tables has no lineage, and importing it again is not enough: its lineage is computed
    again only once the view is deleted from the catalog and imported again, or its SQL changes.

#### Sources

The API names every source as `{system}:{name}`, and the connector maps the systems it knows:

| Source system | Referenced as |
| :--- | :--- |
| BigQuery | The table, with the entry group of the extracted table. The edge resolves only if this connection catalogs the source table in that same entry group. |
| Redshift, MySQL, Oracle, PostgreSQL, SQL Server, Db2, Snowflake, Hive | The table of the matching connector, matched by host and port — by account for Snowflake. A source with no host is skipped. |
| Cloud Storage | **Not resolved** — the API reports Cloud Storage sources at bucket level (`gcs:{bucket}`), which this connector skips with a `google_cloud_lineage_unsupported_source_type` warning. Use the BigQuery connector for load jobs from Cloud Storage. |

Any other system, or a name the connector cannot parse, is logged and skipped. A source repeated
in several links is declared once. Links from systems outside Google Cloud appear only if their
lineage events reached the Data Lineage API; Google does not produce them on its own.

#### Lineage coverage notes

- **Job activity, not table history**: lineage reflects the jobs the API has recorded, over its
  fixed **30-day** retention. A table last written before that window shows no lineage. Views are
  not affected when their SQL can be read and is not legacy SQL.
- Nothing is recorded before the Data Lineage API is **enabled** on the project, and a link is
  not readable as soon as its job ends: on the jobs observed, from about 40 minutes to the next
  day.
- **Cross-project writes**: the API stores a link under the project that **ran the job**, not
  under the table's. With `data_lineage_api` and `data_lineage_streaming`, links under a project the
  service account cannot read are dropped **silently** — grant `roles/datalineage.viewer` there
  too. With `process_crawl`, they are never read.
- With `data_lineage_api`, a service account lacking `datalineage.events.get` gets **no link at
  all**, and no warning is logged.
- A lineage read failure is logged as a warning and the table is imported without lineage; the
  rest of the synchronization continues.

## Required privileges

The connector is **read-only**. Grant the catalog permissions, and the lineage permissions of
the strategy you use.

| Capability | Google APIs read | Permissions required |
| :--- | :--- | :--- |
| Core metadata (entries, fields, properties) | Dataplex catalog (`entryGroups.list`, `entries.list`, `entries.get`) | `dataplex.entryGroups.list`, `dataplex.entries.list`, `dataplex.entries.get` on each scanned project |
| Lineage — views & materialized views | BigQuery metadata (`tables.get`) | `bigquery.tables.get` on each scanned project, e.g. `roles/bigquery.metadataViewer` |
| Lineage — `process_crawl` | Data Lineage API (`processes.list`, `runs.list`, `lineageEvents.list`) | `datalineage.processes.list`, `datalineage.runs.list`, `datalineage.events.list` on each scanned project |
| Lineage — `data_lineage_api` | Data Lineage API (`searchLinks`) | `datalineage.locations.searchLinks`, `datalineage.events.get` on each scanned project, and `datalineage.events.get` on every project that runs jobs writing those tables |
| Lineage — `data_lineage_streaming` | Data Lineage API (`SearchLineageStreaming`) | As `data_lineage_api`, plus `datalineage.events.getFields` on the same projects |

`roles/datalineage.viewer` carries every `datalineage` permission above.

!!! note
    Without `bigquery.tables.get`, the synchronization continues: the connector logs
    `google_dataplex_view_query_permission_denied` once per project each time the scanner opens the
    connection, and the views get the lineage of the configured strategy.

!!! note
    With `process_crawl`, a denied process listing, or denied runs or events, is logged as a
    warning — `google_dataplex_lineage_list_processes_failed` or
    `google_dataplex_lineage_processes_skipped` — once per table, and the affected tables are
    imported without lineage.

Example lineage bindings for a dedicated service account (adapt names, then validate against
your policy):

```bash
PROJECT="<PROJECT_ID>"            # repeat for each scanned project
JOB_PROJECT="<JOB_PROJECT_ID>"    # data_lineage_api / data_lineage_streaming: each project running jobs that write your tables
SA="serviceAccount:<SERVICE_ACCOUNT_EMAIL>"

# Lineage of views: read their SQL (metadata only, no table data)
gcloud projects add-iam-policy-binding "$PROJECT" --member="$SA" \
  --role="roles/bigquery.metadataViewer"

# Lineage of tables, every strategy
gcloud projects add-iam-policy-binding "$PROJECT" --member="$SA" \
  --role="roles/datalineage.viewer"

# Lineage written by jobs run in another project (data_lineage_api, data_lineage_streaming)
gcloud projects add-iam-policy-binding "$JOB_PROJECT" --member="$SA" \
  --role="roles/datalineage.viewer"
```

## Configuration reference

The table below lists the connection properties handled by the Google Dataplex connector.

!!! note
    A template of the configuration file is available in [this repository](https://github.com/zeenea/connector-conf-templates/tree/main/templates).

| Property | Default | Required | Description |
| :--- | :--- | :--- | :--- |
| **General** | | | |
| `name` | — | Yes | Display name shown to catalog users. |
| `code` | — | Yes | Unique connection identifier. Do not change after registration. |
| `connector_id` | — | Yes | Connector type. Must be `google-dataplex-v2`. |
| `enabled` | `true` | No | Whether the connection is active. |
| **Connection & scope** | | | |
| `connection.json_key` | — | Yes | Google Cloud service account credentials: a `file:` URL pointing to the key file, or the JSON content inline as a HOCON triple-quoted string. A bare file path is not supported. See [Connecting to Dataplex](#connecting-to-dataplex). |
| `scope.project_id` | — | Yes | Comma-separated list of the Google Cloud projects whose Dataplex entry groups are cataloged. See [Projects & location](#projects-location). |
| `scope.location_id` | — | Yes | A single location, such as `europe-west1`: where entry groups are listed and entries read, and the lineage location when an entry has none. See [Projects & location](#projects-location). |
| **Proxy** | | | |
| `proxy.scheme` | *(none)* | No | Proxy scheme, `http` or `https`. The proxy is used only when scheme and hostname are both set. |
| `proxy.hostname` | *(none)* | No | Proxy host name. |
| `proxy.port` | *(none)* | Yes, when a proxy is set | Proxy port. Required as soon as `proxy.scheme` and `proxy.hostname` are set: every Dataplex and Data Lineage API call goes over gRPC, and fails without it. |
| `proxy.username` | *(none)* | No | Proxy user name. Used only when a password is also set. |
| `proxy.password` | *(none)* | No | Proxy password. Used only when a user name is also set. |
| **Filtering** | | | |
| `inventory_filters` | *(`filters`)* | No | Which objects are cataloged (`ACCEPT` / `REJECT`), matching on `entry_group`, `project`, `dataset` and `table`. Falls back to the legacy `filters` key when absent. See [Filtering](#filtering). |
| **Lineage** | | | |
| `lineage.strategy` | `data_lineage_api` | No | Lineage strategy: `data_lineage_api`, `data_lineage_streaming` or `process_crawl`. Case-insensitive; any other value fails connection creation. See [Lineage](#lineage). |
| **Quotas** | | | |
| `quota.reads_per_minute` | `400` | No | Client-side cap on read calls per minute, per connection. See [API quotas](#api-quotas). |
| `quota.max_retries` | `10` | No | Retries of a call that fails with `RESOURCE_EXHAUSTED`. |
| `quota.timeout_minutes` | `10` | No | Maximum wait, in minutes, for a quota slot before the call fails. |
| `quota.searches_per_user_per_minute` | `180` | No | Accepted, no effect. |

## Troubleshooting

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| `location_id and project_id parameters are mandatory` | `scope.project_id` or `scope.location_id` missing or empty, or `scope.project_id` holding only commas or spaces | Set both, under `scope` — not under `connection` |
| No object cataloged, warning `google_dataplex_no_entry_groups_found` | `scope.location_id` is not the location of the entries, or holds a list | Set the single location of the BigQuery datasets; declare one connection per location |
| `403` on every call, although the permissions are granted | The Dataplex API or the Data Lineage API is not enabled on the project | Enable the API |
| Objects sync but no lineage appears, with `data_lineage_api`, and no warning | The service account lacks `datalineage.events.get` | Grant `roles/datalineage.viewer` — see [Required privileges](#required-privileges) |
| Lineage missing for tables written by jobs run in another project | `process_crawl` never reads those projects; with the other strategies, the job project is not readable | Switch to `data_lineage_api` or `data_lineage_streaming`, and grant `roles/datalineage.viewer` on the job project |
| Lineage missing for a table written by several jobs, with `process_crawl` | Only the last run of each process is read | Switch to `data_lineage_api` or `data_lineage_streaming` |
| No lineage on old views, warning `google_dataplex_view_query_permission_denied` | The service account cannot read the view definitions, or the BigQuery API is not enabled on the project | Grant `roles/bigquery.metadataViewer` on the project, and enable the BigQuery API — see [Required privileges](#required-privileges) |
| No lineage on old views, warning `google_dataplex_view_query_legacy_sql` | The view is written in BigQuery legacy SQL, which the platform cannot parse | Rewrite the view in GoogleSQL |
| No lineage on old views, warning `google_dataplex_view_query_unreachable` | The scanner cannot reach the BigQuery API | Open port 443 to `bigquery.googleapis.com`, or check the proxy settings |
| No lineage on a view, and no warning | The view was imported before its source tables | Import the source tables, then delete the view from the catalog and import it again — see [Views & materialized views](#views-materialized-views) |
| No lineage from Cloud Storage, warning `google_cloud_lineage_unsupported_source_type` | Cloud Storage sources are not resolved by this connector | Catalog these tables with the BigQuery connector |
| No lineage on a recently enabled project | Google records nothing before the Data Lineage API is enabled on the project | Wait — a job's lineage appears up to 24 hours after it runs. Activity from before the API was enabled is never recovered |
