# Adding an Zeenea Descriptor Format (ZDF) (V2) Connection

## Connectors

The Zeenea Descriptor Format (ZDF) (V2) plugin describes a set of three connectors allowing the management of datasets, visualizations and data processes based on declarative files (`.zeenea` files), instead of connecting to a source system. They are built on the Public SDK: each item is identified by identifiers that **you** declare in the files.

The three connectors are:

| Connector id | Imports |
|---|---|
| `zdf-dataset-v2` | Datasets (and the data processes that produce them) |
| `zdf-visualization-v2` | Visualizations, their fields and their source datasets (and the data processes that produce them) |
| `zdf-lineage-v2` | Data processes only |

!!! note
    These connectors must be used in very specific cases where a traditional connector is not an option. As the items are described by you instead of being discovered, you are responsible for the accuracy of the files, for instance that the items you describe and reference exist. The connectors only check that the files are valid JSON and that they follow the format described in this article.<br />For more information about these connectors, contact your Customer Success Manager.

!!! warning
    ZDF (V2) is **not compatible** with the files written for the [ZDF connectors](../zdf/zdf.md) (`zdf-dataset`, `zdf-visualization`, `zdf-lineage`). See [Migrating from ZDF v1](#migrating-from-zdf-v1).

## Adding a Connection

The three connectors work the same way and share the same configuration parameters.

### Plugin Installation

These connectors are available in the `zdf-connector-plugin`, which also contains the [ZDF (V1) connectors](../zdf/zdf.md).

It can be downloaded here: [Connector Downloads](../zeenea-connectors-list.md).

For more information on how to install a plugin, refer to the article [Installing and Configuring Connectors as a Plugin](../zeenea-connectors-install-as-plugin.md).

### Connection Settings

Creating and configuring connectors is done through a dedicated configuration file located in the `/connections` folder of the relevant scanner.

Read more: [Managing Connections](../../../features-applications/administration/zeenea-managing-connections.md)

Example for a local folder:

```hocon
name = "Sales descriptions"
code = "sales-descriptions"
connector_id = "zdf-dataset-v2"
enabled = true

connection {
  path = "/data/zdf/sales"
}
```

| Parameter | Expected value |
|---|---|
| `name` | The name that will be displayed to catalog users for this connection. |
| `code` | The unique identifier of the connection on the platform. Once registered, this code must not be modified or the connection will be considered as new and the old one removed from the scanner. |
| `connector_id` | The type of connector to be used for the connection: `zdf-dataset-v2`, `zdf-visualization-v2` or `zdf-lineage-v2`. Once defined, this value must not be modified. |
| `enabled` | Optional<br/>Boolean (`true`/`false`) indicating whether the connection is active or not.<br/>Default value: `true` |
| `connection.path` | Path to a file or to a folder containing the description files.<br/>Mandatory if no git repository is declared.<br/>If a git repository is declared, the value can be empty or a path **relative** to the repository root. |
| `connection.git.repository` | Optional<br/>URL of the git repository where to read the files.<br/>Example: `https://git.example.com/acme/descriptions.git` |
| `connection.git.branch` | Optional<br/>Branch to clone. By default, `HEAD` is used. |
| `connection.git.token` | Authentication token.<br/>Replaces the username/password parameters. |
| `connection.git.username` | User name. Requires `connection.git.password`. |
| `connection.git.password` | User password. Requires `connection.git.username`. |
| `connection.git.workdir` | Optional<br/>Local working folder where the git repository is cloned. |
| `connection.git.cleandir` | Optional<br/>Boolean (`true`/`false`) indicating whether the working folder is deleted after processing. If deleted, the repository is cloned again at each operation, otherwise it is only updated.<br/>Default value: `false` |

!!! note
    When a git repository is declared, an authentication is required: either `connection.git.token`, or both `connection.git.username` and `connection.git.password`.

## Description Files

### Discovery

The connector recursively searches all regular files with the extension `.zeenea`, starting from the search root. The root can also be a single `.zeenea` file.

- Without git repository, the root is `connection.path`.
- With a git repository, the repository is cloned into the working folder (or updated if it is already there), and the root is the working folder followed by `connection.path`.

### Structure

Description files are JSON files. The root is an object whose attributes depend on the connector.

| Connector | Attribute | Type | Description |
|---|---|---|---|
| `zdf-dataset-v2` | `datasets` | `List<ZdfDataset>` | Datasets |
| | `lineage` | `List<ZdfProcess>` | Data processes linked to the datasets |
| `zdf-visualization-v2` | `visualizations` | `List<ZdfVisualization>` | Visualizations |
| | `lineage` | `List<ZdfProcess>` | Data processes linked to the datasets of the visualizations |
| `zdf-lineage-v2` | `lineage` | `List<ZdfProcess>` | Data processes |

All the root attributes are optional. A file with no content to import is `{ "datasets": [], "lineage": [] }` (or the equivalent for the other connectors).

Example files are given for each connector (the examples are valid files that the connectors can read as they are):

- [example_datasets_description.zeenea](examples/dataset/example_datasets_description.zeenea)
- [example_visualization_description.zeenea](examples/visualization/example_visualization_description.zeenea)
- [example_dataprocess_description.zeenea](examples/lineage/example_dataprocess_description.zeenea)

### Invalid files

If a file is not valid JSON, or if an item of the file is invalid (a missing mandatory attribute, for instance), an error is written in the scanner logs. The other files of the connection are not affected. What is ignored in the invalid file depends on the connector:

| Connector | Invalid item | Ignored |
|---|---|---|
| `zdf-lineage-v2` | A data process | **The whole file** |
| `zdf-dataset-v2` | A dataset | **The datasets of the file** |
| `zdf-visualization-v2` | A visualization (including a missing `fields`), or one of its source datasets | **The visualizations and datasets of the file** |
| `zdf-dataset-v2`, `zdf-visualization-v2` | A data process | The data processes of the file, from the invalid one onwards. The datasets and visualizations of the file are still imported. |

The invalid items must be fixed to import what is ignored.

!!! note
    The connector does not check that the items and fields you reference exist, nor that a field belongs to the dataset it is supposed to belong to.

!!! note
    Even when a file is ignored, the data sources and the properties it declares are still declared by the connection (see [Data sources](#data-sources) and [Properties](#properties)).

## Identifying items

Each item is identified by identifiers that you declare in the file. This is what lets the platform recognize an item, for instance to match a table described in a ZDF file with the same table imported by another connector.

| Attribute | Description |
|---|---|
| `itemIdentifier` | **Mandatory.** The identifier of the item: a list of `{ "key": ..., "value": ... }` entries. |
| `dataSourceIdentifier` | Optional. The identifier of the data source the item belongs to, in the same form. If it is not set, the item belongs to the data source of the connection. |
| `labelIdentifier` | Optional, for datasets and visualizations. The hierarchy under which the item is listed in the inventory, as a list of texts. The name of the item is appended to it. If it is not set (or empty), the item is listed under its name only, without hierarchy. |

Example:

```json
{
  "name": "invoices",
  "itemIdentifier": [
    { "key": "database", "value": "billing" },
    { "key": "schema", "value": "dbo" },
    { "key": "table", "value": "invoices" }
  ],
  "dataSourceIdentifier": [
    { "key": "host", "value": "sql.example.com" },
    { "key": "port", "value": "1433" }
  ],
  "labelIdentifier": ["billing", "dbo"]
}
```

The item above is listed under `billing > dbo > invoices`. Without `labelIdentifier`, it would be listed under `invoices` alone.

!!! warning
    - **The order of the keys matters.** `[database, table]` and `[table, database]` are two different identifiers. Once items are imported, changing the keys, their values or their order makes the platform consider them as new items, and the old ones are removed.
    - Two items of a connection must not share the same `itemIdentifier` and `dataSourceIdentifier`. The first one found is kept, and a warning is logged for the others: an item is never listed twice in the inventory.

### Data sources

The connection declares one data source per distinct `dataSourceIdentifier` found on the items of its files, plus the data source of the connection itself when an item relies on it (or when no item declares any). The data source of the connection is named `ZDF <connection code>`; the others are named after the values of their identifier, separated by spaces.

### Referencing items

The datasets referenced by the processes and by the `sourceDatasets` of a dataset, and the fields referenced by `sourceField`, are described with the same `itemIdentifier` and `dataSourceIdentifier` as the items themselves, see [ZdfDatasetRef](#zdfdatasetref). To reference an item imported by **another connection or connector**, copy both of its identifiers.

!!! note
    A reference without `dataSourceIdentifier` designates an item of the data source of the item holding the reference. To make an item referenceable from another ZDF connection, declare a `dataSourceIdentifier` on it (for instance the `host` and `port` of the system it lives in) and use the same one in the references.

## Format Details

!!! note
    Attributes marked "*" are mandatory. If one is missing, the item is invalid: see [Invalid files](#invalid-files) for what is then ignored.

### ZdfDataset

| Attribute | Type | Description |
|---|---|---|
| `itemIdentifier`* | `List<ZdfIdentificationProperty>` | Dataset identifier |
| `dataSourceIdentifier` | `List<ZdfIdentificationProperty>` | Data source identifier |
| `labelIdentifier` | `List<Text>` | Inventory hierarchy, the dataset name being appended. By default, the dataset is listed under its name only. |
| `name`* | `Text` | Dataset name |
| `description` | `Text` | Dataset description, in Markdown |
| `owner` | `ZdfOwner` | Dataset contact |
| `fields`* | `List<ZdfField>` | Dataset fields |
| `foreignKeys` | `List<ZdfForeignKey>` | Foreign keys |
| `sourceDatasets` | `List<ZdfDatasetRef>` | Datasets this dataset comes from: the source lineage. Default value: none. See [ZdfDatasetRef](#zdfdatasetref). |
| `properties` | `Map<Text, Text>` | [Properties](#properties) of the dataset |

### ZdfVisualization

| Attribute | Type | Description |
|---|---|---|
| `itemIdentifier`* | `List<ZdfIdentificationProperty>` | Visualization identifier |
| `dataSourceIdentifier` | `List<ZdfIdentificationProperty>` | Data source identifier |
| `labelIdentifier` | `List<Text>` | Inventory hierarchy, the visualization name being appended. By default, the visualization is listed under its name only. |
| `name`* | `Text` | Visualization name |
| `description` | `Text` | Visualization description, in Markdown |
| `owner` | `ZdfOwner` | Visualization contact |
| `fields`* | `List<ZdfField>` | Visualization fields, described like those of a dataset (may be empty) |
| `sourceDatasets` | `List<ZdfDataset>` | Datasets the visualization comes from: the source lineage |
| `properties` | `Map<Text, Text>` | [Properties](#properties) of the visualization |

The `sourceDatasets` represent the access to the data of the visualization, and give its source lineage. They are inventoried and imported independently of the visualization, which only links to them. Each of them needs its own identifiers, like any dataset. Datasets shared between several visualizations must be described with the `zdf-dataset-v2` connector.

### ZdfProcess

| Attribute | Type | Description |
|---|---|---|
| `itemIdentifier`* | `List<ZdfIdentificationProperty>` | Process identifier |
| `dataSourceIdentifier` | `List<ZdfIdentificationProperty>` | Data source identifier |
| `name`* | `Text` | Process name |
| `description` | `Text` | Process description, in Markdown |
| `owner` | `ZdfOwner` | Process contact |
| `inputs`* | `List<ZdfDatasetRef>` | Datasets read by the process (may be empty) |
| `outputs`* | `List<ZdfDatasetRef>` | Datasets written by the process (may be empty) |
| `operations` | `List<ZdfOperation>` | Field to field lineage |
| `properties` | `Map<Text, Text>` | [Properties](#properties) of the process |

### ZdfField

| Attribute | Type | Description |
|---|---|---|
| `name`* | `Text` | Field name |
| `itemIdentifier` | `List<ZdfIdentificationProperty>` | Field identifier. By default, the identifier of the dataset followed by `{ "key": "field_key", "value": "<field name>" }`. |
| `description` | `Text` | Field description, in Markdown |
| `nativeType` | `Text` | Type of the field in its source. If not set, `dataType` is used. |
| `dataType` | `Text` | Platform type of the field. If not set, `nativeType` is used. Allowed values: `boolean`, `byte`, `short`, `integer`, `long`, `float`, `double`, `string`, `date`, `timestamp`, `binary`, `struct`, `unknown` (any other value is `unknown`). |
| `nullable` | `Boolean` | The field can be null. Default value: `false`. |
| `multivalued` | `Boolean` | The field can contain several values. Default value: `false`. |
| `primaryKey` | `Boolean` | The field is part of the primary key. Default value: `false`. |
| `properties` | `Map<Text, Text>` | [Properties](#properties) of the field |
| `sourceField` | `List<ZdfFieldRef>` | The fields this field comes from: the field to field source lineage. Default value: none. See [ZdfFieldRef](#zdffieldref). |

### ZdfFieldRef

A reference to the source of a field, by the identifiers of the **field**.

| Attribute | Type | Description |
|---|---|---|
| `itemIdentifier`* | `List<ZdfIdentificationProperty>` | The full identifier of the source field: the one it declares or, by default, the identifier of its dataset (or visualization) followed by `{ "key": "field_key", "value": "<field name>" }` |
| `dataSourceIdentifier` | `List<ZdfIdentificationProperty>` | Data source of the source field. By default, the data source of the item holding the field. |

`sourceField` is available on the fields of datasets and of visualizations. Like the `operations` of a process, it is not checked: the connector does not verify that the referenced field exists. A `sourceField` without `itemIdentifier` makes the item holding the field fail at extraction.

### ZdfDatasetRef

A reference to a dataset, used in the `inputs` and `outputs` of a process and in the `sourceDatasets` of a dataset.

| Attribute | Type | Description |
|---|---|---|
| `itemIdentifier`* | `List<ZdfIdentificationProperty>` | Identifier of the dataset |
| `dataSourceIdentifier` | `List<ZdfIdentificationProperty>` | Identifier of the data source of the dataset. If not set, the data source of the item holding the reference. |

### ZdfOperation

A field to field lineage: the `targets` fields are computed from the `sources` fields. The fields are referenced like datasets (see [ZdfDatasetRef](#zdfdatasetref)), their `itemIdentifier` being the **full identifier of the field**, with the same keys as the field declares (or, by default, the identifier of its dataset followed by `{ "key": "field_key", "value": "<field name>" }`).

| Attribute | Type | Description |
|---|---|---|
| `sources`* | `List<ZdfDatasetRef>` | Source fields. At least one. |
| `targets`* | `List<ZdfDatasetRef>` | Target fields. At least one. |

`operations` are optional. When an operation is declared, it needs at least one source and one target, otherwise the process is invalid (see [Invalid files](#invalid-files)).

### ZdfForeignKey

| Attribute | Type | Description |
|---|---|---|
| `datasetIdentifier`* | `List<ZdfIdentificationProperty>` | Identifier of the target dataset (the one holding the primary key). The target dataset is in the same data source as the dataset holding the foreign key. |
| `sourceFields`* | `List<Text>` | Names of the fields of the current dataset |
| `targetFields`* | `List<Text>` | Names of the fields of the target dataset |
| `name` | `Text` | Name of the foreign key. By default `fk_` followed by the values of the identifier of the target dataset. |

!!! note
    A foreign key always links two datasets of the same data source: there is no `dataSourceIdentifier` on a foreign key.

!!! note
    The fields of the target dataset are designated by their name: they are identified by the identifier of the target dataset followed by `{ "key": "field_key", "value": "<field name>" }`. The target dataset must therefore not declare its own `itemIdentifier` on those fields.

### ZdfOwner

| Attribute | Type | Description |
|---|---|---|
| `role`* | `Text` | Contact role |
| `email`* | `Text` | Contact e-mail address |
| `firstname` | `Text` | Contact first name |
| `lastname` | `Text` | Contact last name |

!!! note
    A contact whose `role` is empty or whose `email` is not a valid address is ignored, without error.

### ZdfIdentificationProperty

| Attribute | Type | Description |
|---|---|---|
| `key`* | `Text` | Name of the identification property |
| `value`* | `Text` | Value of the identification property |

## Properties

The `properties` attribute of a dataset, a visualization, a process or a field is an object whose keys are the names of the properties and whose values are texts. The same names can be used on any kind of item.

```json
"properties": {
  "Type": "Table",
  "Location": "s3://example-bucket/crm/customers/",
  "Number of Rows": "1250000",
  "Business domain": "Sales"
}
```

- **Properties are declared dynamically.** Each connection declares the properties it finds in the `properties` of **its own files**, and only them: there is no list of properties to follow, and nothing is declared in advance. The values are set on the items that hold them. Property names are case sensitive and are used as written: `Number of Rows` and `number of rows` are two different properties.
- Values are imported as text: `7` is imported as `"7"`.
- `Type`, `Catalog`, `Schema` and `Database` are recognized by the platform as classification properties and are imported as such. Any other name is imported as a text property.

See the [example files](#structure) for properties on each kind of item. Names commonly used for the description of a source are `Format`, `Location`, `Number of Rows`, `Disk Usage`, `Tags`, `Project`, `Source System`, `Origin`, `Created By`, `Creation Date`, `Update Date` or `Comments` for datasets and visualizations, and `Length` or `Encoding` for fields.

## Migrating from ZDF v1

The connection settings are the same, only the `connector_id` changes. The format of the files changes as follows.

| ZDF v1 | ZDF v2 |
|---|---|
| `path` of a dataset, visualization or process | Removed. Declare `itemIdentifier`, and `labelIdentifier` for the inventory hierarchy (optional). |
| Item without `path` (default path) | Not supported: `itemIdentifier` is mandatory. |
| Source properties as attributes of a dataset, a visualization or a field (`type`, `format`, `location`, `numberOfRows`, `length`...) | Moved into `properties`, under the property name: `"properties": { "Type": "Table", "Number of Rows": "42" }`. The former attributes are ignored. |
| `identificationKey`, or `connectionCode` and `zeepath`, in `inputs` and `outputs` | `itemIdentifier` and `dataSourceIdentifier` of the referenced dataset. |
| `dataset` of a foreign key (a path) | `datasetIdentifier`, the identifier of the target dataset. |
| `datasets` of a visualization | Renamed `sourceDatasets`. A visualization now declares its own `fields` (mandatory, possibly empty). |
| No field to field lineage | `operations` on processes, and `sourceField` on the fields of datasets and visualizations. |

!!! warning
    A ZDF v2 connection is a new connection: plan its introduction, and check with your Customer Success Manager before replacing a connection that is in production.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| No item is imported from a file | The file, or one of its items, is invalid: part or all of the file is ignored, depending on the connector (see [Invalid files](#invalid-files)) | The scanner logs for a `zdf_file_read_failed` error: it gives the `file` (relative to the connection path), the `line` and `column`, the `json_path` of the faulty element and the `reason`; the JSON syntax (for instance a line break inside a string must be written `\n`); the mandatory attributes (`itemIdentifier`, `name`, `fields`, `inputs`, `outputs`; `fields` is also mandatory on visualizations) |
| Items are removed and created again after an edit | The identifier (keys, values or order) changed | Restore the previous `itemIdentifier` and `dataSourceIdentifier` |
| A lineage link is not displayed | The referenced item is not found with these identifiers | The `itemIdentifier` **and** the `dataSourceIdentifier` of the reference, copied from the referenced item |
| A contact is not displayed | The `role` is empty or the `email` is not valid | The `owner` attribute |
| A property is missing | The property is not in the `properties` of the file read by this connection (names are case sensitive), or the former attribute is still used | The [Properties](#properties) of the item; move the former attributes into `properties` |
| The connection cannot be created | Neither `connection.path` nor a git repository is set, an absolute path is used with git, or the git authentication is missing | The connection file |
