---
search:
  boost: 0.6
---

# Snowflake (V2) Release Notes

The latest version of the **Snowflake** connector plugin is available for download from the [Connector Downloads](../connectors-list.md) page.

## December 2, 2026 — Version 1.0.0

Initial release of the Snowflake (V2) connector, based on the Public SDK.

**Enhancements**

Main improvements compared to Snowflake (V1):

* **Simplified catalog import**: Assets are selected from a hierarchical tree.
* **More robust lineage**: Assets include a data source identifier and a standard item identifier, ensuring that lineage links resolve to the correct objects.
* **Simplified configuration**: The multi-database and multi-account flags have been removed, and filters use the Public SDK format.
* The connector configuration is validated at startup, with clear error messages.
* Each Snowflake account appears as a separate data source in the catalog.
* A private key can be configured per account, with a fallback to the connection-level key.
* In multi-account setups, an account that fails is skipped with a warning instead of blocking the import.
* User-defined tags are imported from tables and columns, in addition to system classification tags.
* Dynamic tables are identified as such, along with their lineage.
* Primary and foreign keys and Snowpipe lineage are retrieved in bulk, and extraction is multi-threaded, reducing extraction time and induced Snowflake costs.
* **Improved data preview**: More data types are supported, and geography and geometry values are displayed in WKT format.
* Snowflake Data Metric Function (DMF) results, including expectations and anomaly detection, are imported as data quality checks. This capability is available in <span class="preview-tag">Preview</span>.