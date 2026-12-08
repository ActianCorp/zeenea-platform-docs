---
search:
  boost: 2.0
---

# Connector Downloads

!!! note
    * Some plugins require a minimum version of the scanner.
    * The latest version of the scanner can be downloaded from your instance: `https://[instance-name].zeenea.app/admin/settings/scanners`
    * A plugin can contain several connectors.
    * Template files for configuring each connector are available in the [Github repository](https://github.com/zeenea/connector-conf-templates/tree/main/templates).
    * For more information about installation, see [Actian Data Intelligence Scanner Setup](../scanners/scanner-setup.md).

Connectors are available in two generations based on the SDK used to build them: **Public SDK** connectors and **Private SDK** connectors.

!!! tip "Recommendation"
    Public SDK connectors are the latest generation of connectors and are the recommended option.

## Public SDK Connectors (Recommended)

| Connector | Plugin | Scanner Minimum Version | Download Link |
|---|---|---|---|
| [Google Dataplex (V2)](./google-dataplex-v2/google-dataplex-v2.md) | Google Cloud V2 | 88 | [google-cloud-v2-connector-plugin-1.0.1.zip](https://plugins.zeenea.app/google-cloud-v2-connector-plugin/google-cloud-v2-connector-plugin-1.0.1.zip) |
| [Microsoft Fabric](./ms-fabric/ms-fabric.md)<br />[Microsoft PowerBI Online (V2)](./powerbi-saas-v2/powerbi-saas-v2.md) | MS Fabric<br />PowerBI V2 | 96 | [msfabric-connector-plugin-2.3.1.zip](https://plugins.zeenea.app/msfabric-connector-plugin/msfabric-connector-plugin-2.3.1.zip) |
| [Snowflake (V2)](./snowflake-v2/snowflake-v2.md) | Snowflake | 104 | [snowflake-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/snowflake-connector-plugin/snowflake-connector-plugin-1.0.0.zip) |
| [Tableau (V2)](./tableau-v2/tableau-v2.md) | Tableau V2 | 99 | [tableau-v2-connector-plugin-1.5.0.zip](https://plugins.zeenea.app/tableau-v2-connector-plugin/tableau-v2-connector-plugin-1.5.0.zip) |
| [Tibco Spotfire (V2)](./tibco-spotfire-v2/tibco-spotfire-v2.md) | Tibco V2 | 88 | [tibco-v2-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/tibco-v2-connector-plugin/tibco-v2-connector-plugin-1.0.0.zip) |

## Private SDK Connectors (Legacy)

| Connector | Plugin | Scanner Minimum Version | Download Link |
|---|---|---|---|
| [Actian Informix](./actian-informix/actian-informix.md)<br />[Actian Ingres](./actian-ingres/actian-ingres.md)<br />[Actian Zen](./actian-zen/actian-zen.md)<br />[Amazon AWS Redshift](./aws-redshift/aws-redshift.md)<br />[Greenplum](./greenplum/greenplum.md)<br />[IBM DB2](./db2/db2.md)<br />[MariaDB](./mariadb/mariadb.md)<br />[Microsoft SQL Server](./sqlserver/sqlserver.md)<br />[MySQL](./mysql/mysql.md)<br />[Oracle RDBMS](./oracle/oracle.md)<br />[Postgres SQL](./postgresql/postgresql.md)<br />[Netezza](./netezza/netezza.md)<br />[Snowflake](./snowflake/snowflake.md)<br />[Sybase IQ](./sybase-iq/sybase-iq.md)<br />[Teradata](./teradata/teradata.md)<br />[*Generic JDBC*](./generic-jdbc/generic-jdbc.md) | JDBC | 78 | [jdbc-connector-plugin-1.5.6.zip](https://plugins.zeenea.app/jdbc-connector-plugin/jdbc-connector-plugin-1.5.6.zip) |
| [Actian DataConnect](./actian-dataconnect/actian-dataconnect.md) | Actian DataConnect | 76 | [actian-dataconnect-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/actian-dataconnect-connector-plugin/actian-dataconnect-connector-plugin-1.0.0.zip) |
| [Agile Data Engine (Solita)](./agile-data-engine-solita/agile-data-engine-solita.md) | Solita | 54 | [solita-connector-plugin-0.2.0.zip](https://plugins.zeenea.app/solita-connector-plugin/solita-connector-plugin-0.2.0.zip) |
| [Aliyun DataWorks MaxCompute](./aliyun-dataworks-maxcompute/aliyun-dataworks-maxcompute.md) | Aliyun | 54 | [aliyun-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/aliyun-connector-plugin/aliyun-connector-plugin-1.0.0.zip) |
| [Atlas](./atlas/atlas.md)<br />[Impala](./impala/impala.md)<br />[Apache Hive](./hive/hive.md)<br />[Apache HDFS](./hdfs/hdfs.md) | Hadoop | 84 | CDP (latest):<br />[hadoop-connector-plugin-4.5.4.zip](https://plugins.zeenea.app/hadoop-connector-plugin/hadoop-connector-plugin-4.5.4.zip)<br />Cloudera 5:<br />[hadoop-connector-plugin-4.5.4-cdh5.zip](https://plugins.zeenea.app/hadoop-connector-plugin/hadoop-connector-plugin-4.5.4-cdh5.zip)<br />Cloudera 6:<br />[hadoop-connector-plugin-4.5.4-cdh6.zip](https://plugins.zeenea.app/hadoop-connector-plugin/hadoop-connector-plugin-4.5.4-cdh6.zip) |
| [AWS Athena](./aws-athena/aws-athena.md)<br />[AWS DynamoDB](./aws-dynamodb/aws-dynamodb.md)<br />[AWS Glue (Data Catalog)](./aws-glue-data-catalog/aws-glue-data-catalog.md)<br />[AWS Glue (ETL)](./aws-glue-etl/aws-glue-etl.md)<br />[Amazon S3](./amazon-s3/amazon-s3.md) | AWS | 54 | [aws-connector-plugin-3.6.6.zip](https://plugins.zeenea.app/aws-connector-plugin/aws-connector-plugin-3.6.6.zip) |
| [Azure ADLS Gen 2](./azure-data-lake/azure-data-lake.md)<br />[Azure Data Factory](./azure-data-factory/azure-data-factory.md)<br />[Azure Purview](./azure-purview/azure-purview.md)<br />[Azure Synapse Analytics](./azure-synapse/azure-synapse.md) | Azure | 54 | [azure-connector-plugin-1.7.0.zip](https://plugins.zeenea.app/azure-connector-plugin/azure-connector-plugin-1.7.0.zip) |
| [Cassandra](./cassandra/cassandra.md) | Cassandra | 54 | [cassandra-connector-plugin-1.1.0.zip](https://plugins.zeenea.app/cassandra-connector-plugin/cassandra-connector-plugin-1.1.0.zip) |
| [Couchbase](./couchbase/couchbase.md) | Couchbase | 54 | [couchbase-connector-plugin-1.1.0.zip](https://plugins.zeenea.app/couchbase-connector-plugin/couchbase-connector-plugin-1.1.0.zip) |
| [Custom Item CSV](./custom-items-csv.md) (*deprecated*) | CSV | 54 | [csv-connector-plugin-2.0.0.zip](https://plugins.zeenea.app/csv-connector-plugin/csv-connector-plugin-2.0.0.zip) |
| [Databricks Hive Metastore](./databricks-hive-metastore/databricks-hive-metastore.md)<br />[Databricks Unity Catalog REST](./databricks-unity-rest/databricks-unity-rest.md)<br />[Databricks Unity Catalog JDBC](./databricks-unity-jdbc/databricks-unity-jdbc.md) | Databricks | 102 | [databricks-connector-plugin-2.3.1.zip](https://plugins.zeenea.app/databricks-connector-plugin/databricks-connector-plugin-2.3.1.zip) |
| [Dataiku](./dataiku/dataiku.md) | Dataiku | 54 | [dataiku-connector-plugin-1.2.0.zip](https://plugins.zeenea.app/dataiku-connector-plugin/dataiku-connector-plugin-1.2.0.zip) |
| [DBT](./dbt/dbt.md)<br />[DBT Cloud](./dbt-cloud/dbt-cloud.md) | DBT | 104 | [dbt-connector-plugin-3.1.2.zip](https://plugins.zeenea.app/dbt-connector-plugin/dbt-connector-plugin-3.1.2.zip) |
| [Denodo](./denodo/denodo.md) | Denodo | 89 | [denodo-connector-plugin-1.3.7.zip](https://plugins.zeenea.app/denodo-connector-plugin/denodo-connector-plugin-1.3.7.zip) |
| [Elasticsearch](./elasticsearch/elasticsearch.md) | Elasticsearch | 54 | [elasticsearch-connector-plugin-1.0.1.zip](https://plugins.zeenea.app/elasticsearch-connector-plugin/elasticsearch-connector-plugin-1.0.1.zip) |
| [Google BigQuery](./google-bigquery/google-bigquery.md)<br />[Google Cloud Storage](./google-cloud-storage/google-cloud-storage.md)<br />[Google Data Catalog](./google-data-catalog/google-data-catalog.md)<br />[Google Data Lineage](./google-data-lineage/google-data-lineage.md)<br />[Google Dataplex](./google-dataplex/google-dataplex.md) | Google Cloud | 78 | [google-cloud-connector-plugin-1.8.0.zip](https://plugins.zeenea.app/google-cloud-connector-plugin/google-cloud-connector-plugin-1.8.0.zip) |
| [InfluxDB](./influxdb/influxdb.md) | InfluxDB | 54 | [influxdb-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/influxdb-connector-plugin/influxdb-connector-plugin-1.0.0.zip) |
| [Informatica Data Integration](./informatica/informatica.md) | Informatica | 54 | [informatica-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/informatica-connector-plugin/informatica-connector-plugin-1.0.0.zip) |
| [Local Filesystem](./local-filesystem/local-filesystem.md) | Local Filesystem | 84 | [local-file-system-connector-plugin-84.zip](https://plugins.zeenea.app/local-file-system-connector-plugin/local-file-system-connector-plugin-84.zip) |
| [Kafka](./kafka/kafka.md) | Kafka | 54 | [kafka-connector-plugin-1.6.2.zip](https://plugins.zeenea.app/kafka-connector-plugin/kafka-connector-plugin-1.6.2.zip) |
| [Generic Lineage](./generic-lineage.md) (*Deprecated*) | Lineage | 54 | [lineage-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/lineage-connector-plugin/lineage-connector-plugin-1.0.0.zip) |
| [Looker](./looker/looker.md) | Looker | 70 | [looker-connector-plugin-3.4.4.zip](https://plugins.zeenea.app/looker-connector-plugin/looker-connector-plugin-3.4.4.zip) |
| [Matillion](./matillion/matillion.md)<br />[Matillion DPC](./matillion-dpc/matillion-dpc.md) | Matillion | 85 | [matillion-connector-plugin-5.1.2.zip](https://plugins.zeenea.app/matillion-connector-plugin/matillion-connector-plugin-5.1.2.zip) |
| [MicroStrategy](./microstrategy/microstrategy.md) | MicroStrategy | 54 | [microstrategy-connector-plugin-2.8.0.zip](https://plugins.zeenea.app/microstrategy-connector-plugin/microstrategy-connector-plugin-2.8.0.zip) |
| [MongoDB](./mongodb/mongodb.md) | MongoDB | 54 | [mongodb-connector-plugin-1.1.2.zip](https://plugins.zeenea.app/mongodb-connector-plugin/mongodb-connector-plugin-1.1.2.zip) |
| [OpenAPI](./openapi/openapi.md) | OpenAPI | 78 | [openapi-connector-plugin-2.3.0.zip](https://plugins.zeenea.app/openapi-connector-plugin/openapi-connector-plugin-2.3.0.zip) |
| [Palantir Foundry](./palantir/palantir.md) | Palantir | 104 | [palantir-connector-plugin-1.7.1.zip](https://plugins.zeenea.app/palantir-connector-plugin/palantir-connector-plugin-1.7.1.zip) |
| [Microsoft PowerBI Report Server](./powerbi-report-server/powerbi-report-server.md) | PowerBI Report | 78 | [powerbi-report-connector-plugin-84.zip](https://plugins.zeenea.app/powerbi-report-connector-plugin/powerbi-report-connector-plugin-84.zip) |
| [Microsoft PowerBI Online ](./powerbi-saas.md) (*Deprecated*) | PowerBI | 54 | [powerbi-connector-plugin-1.16.4.zip](https://plugins.zeenea.app/powerbi-connector-plugin/powerbi-connector-plugin-1.16.4.zip) |
| [Microsoft SSAS](./ssas/ssas.md)<br />[Microsoft SSIS](./ssis/ssis.md)<br />[Microsoft SSRS](./ssrs/ssrs.md) | SQLServer Services | 101 | [sqlserver-services-connector-plugin-1.13.0.zip](https://plugins.zeenea.app/sqlserver-services-connector-plugin/sqlserver-services-connector-plugin-1.13.0.zip) |
| [Microsoft Dynamics 365](./dynamics365/dynamics365.md)<br />[Microsoft Dynamics AX](./dynamics-ax/dynamics-ax.md)<br />[Oracle E-Business Suite](./oracle-ebusiness-suite/oracle-ebusiness-suite.md)<br />[Oracle JD Edwards](./oracle-jd-edwards/oracle-jd-edwards.md)<br />[Oracle PeopleSoft](./oracle-peoplesoft/oracle-peoplesoft.md)<br />[Oracle Siebel](./oracle-siebel/oracle-siebel.md)<br />[Salesforce](./salesforce/salesforce.md)<br />[SAP](./sap-safyr/sap-safyr.md)<br />[SAP BW](./sap-bw-safyr/sap-bw-safyr.md) | Safyr (*) | 54 | [silwood-safyr-connector-plugin-3.1.2.zip](https://plugins.zeenea.app/silwood-safyr-connector-plugin/silwood-safyr-connector-plugin-3.1.2.zip) |
| [SAP BW (Bluetelligence)](./sap-bw-bluetelligence/sap-bw-bluetelligence.md) | Bluetelligence | 88 | [bluetelligence-connector-plugin-1.0.1.zip](https://plugins.zeenea.app/bluetelligence-connector-plugin/bluetelligence-connector-plugin-1.0.1.zip) |
| [Salesforce](./salesforce2/salesforce2.md) | Salesforce | 88 | [salesforce-connector-plugin-1.1.0.zip](https://plugins.zeenea.app/salesforce-connector-plugin/salesforce-connector-plugin-1.1.0.zip) |
| [Qlik Sense Enterprise](./qlik-sense/qlik-sense.md)<br />[Qlik Cloud](./qlik-cloud/qlik-cloud.md) | Qlik | 54 | [qlik-connector-plugin-2.0.2.zip](https://plugins.zeenea.app/qlik-connector-plugin/qlik-connector-plugin-2.0.2.zip) |
| [SAP Analytics Cloud](./sap-analytics-cloud/sap-analytics-cloud.md)<br />[SAP BO](./sap-bo/sap-bo.md) | SAP | 66 | [sap-connector-plugin-2.0.3.zip](https://plugins.zeenea.app/sap-connector-plugin/sap-connector-plugin-2.0.3.zip) |
| [SAS Data Integration](./sas-data-integration/sas-data-integration.md)<br />[SAS Database](./sas-db/sas-db.md) | SAS | 70 | [sas-connector-plugin-1.3.0.zip](https://plugins.zeenea.app/sas-connector-plugin/sas-connector-plugin-1.3.0.zip) |
| [Splunk](./splunk/splunk.md) | Splunk | 54 | [splunk-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/splunk-connector-plugin/splunk-connector-plugin-1.0.0.zip) |
| [Tableau](./tableau.md) (*Deprecated*) | Tableau | 54 | [tableau-connector-plugin-4.2.2.zip](https://plugins.zeenea.app/tableau-connector-plugin/tableau-connector-plugin-4.2.2.zip) |
| [Talend ETL](./talend/talend.md) | Talend | 70 | [talend-connector-plugin-1.5.3.zip](https://plugins.zeenea.app/talend-connector-plugin/talend-connector-plugin-1.5.3.zip) |
| [Tibco Data Virtualization](./tibco-data-virtualization/tibco-data-virtualization.md)<br />[Tibco Spotfire](./tibco-spotfire.md) (*Deprecated*) | Tibco | 54 | [tibco-connector-plugin-4.0.1.zip](https://plugins.zeenea.app/tibco-connector-plugin/tibco-connector-plugin-4.0.1.zip) |
| [Generic Dataset](./generic-dataset.md) (\*\*) (*Deprecated*) | Generic Dataset | 54 | [dataset-connector-plugin-1.0.0.zip](https://plugins.zeenea.app/dataset-connector-plugin/dataset-connector-plugin-1.0.0.zip) |
| [Actian Data Intelligence Descriptor Format Dataset](./zdf/zdf.md) (\*\*) | Generic Dataset | 103 | [zdf-connector-plugin-2.0.2.zip](https://plugins.zeenea.app/zdf-connector-plugin/zdf-connector-plugin-2.0.2.zip) |
| [Actian Data Intelligence Descriptor Format Visualization](./zdf/zdf.md) (\*\*) | Generic Visualization | 103 | [zdf-connector-plugin-2.0.2.zip](https://plugins.zeenea.app/zdf-connector-plugin/zdf-connector-plugin-2.0.2.zip) |
| [Actian Data Intelligence Descriptor Format Lineage](./zdf/zdf.md) (\*\*) | Generic Lineage | 103 | [zdf-connector-plugin-2.0.2.zip](https://plugins.zeenea.app/zdf-connector-plugin/zdf-connector-plugin-2.0.2.zip) |

(*) Safyr connectors require Safyr third party solution from Silwood.

(\*\*) This connector is restricted to specific use cases. Read its documentation carefully.