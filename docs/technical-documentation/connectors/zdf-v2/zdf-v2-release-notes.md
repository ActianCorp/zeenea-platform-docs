---
search:
  boost: 0.6
---

# Zeenea Descriptor Format (ZDF) (V2) Release Notes

The latest version of the **ZDF** connector plugin is available for download from the [Connector Downloads](../zeenea-connectors-list.md) page.

## December 30, 2026 — Version 3.0.0

**New Features**

Added the `zdf-dataset-v2`, `zdf-visualization-v2` and `zdf-lineage-v2` connectors, the Public SDK version of the ZDF connectors. They are provided by the same `zdf-connector-plugin` as the existing ZDF connectors, which are not modified.

* Items are identified by the `itemIdentifier` and `dataSourceIdentifier` declared in the description files, so that an item described in a ZDF file can be matched with the same item imported by another connector. The `labelIdentifier` attribute sets the hierarchy under which a dataset or a visualization is listed in the inventory.
* The source properties of datasets, visualizations, data processes and fields (`Type`, `Format`, `Location`, `Number of Rows`, `Length`...) are declared in a `properties` object, under the name of the property. Properties are declared dynamically by each connection from its own files.
* Added field to field lineage: `operations` on data processes, and `sourceField` on the fields of datasets and visualizations.
* Datasets can declare their source datasets with `sourceDatasets`.
* Visualizations now declare their own `fields`, and their source datasets in `sourceDatasets` (formerly `datasets`).
* Foreign keys reference their target dataset with `datasetIdentifier`.

**Enhancements**

* An item declared twice with the same identifiers in a connection is listed once in the inventory, and a warning is logged for the duplicates.
* When a file cannot be read, a `zdf_file_read_failed` error is written on a single line in the scanner logs, with the file, the line and column, the JSON path of the faulty element and the reason. The other files of the connection are not affected.
* The git credentials (token, user name and password) are masked in the scanner logs.

!!! warning
    ZDF (V2) is not compatible with the files written for the ZDF (V1) connectors: `path`, `zeepath`, `identificationKey` and `connectionCode` are not read anymore. See [Migrating from ZDF v1](zdf-v2.md#migrating-from-zdf-v1). A ZDF (V2) connection is a new connection: contact your Customer Success Manager before replacing a ZDF (V1) connection that is in production.
