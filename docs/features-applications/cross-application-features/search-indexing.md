# Understanding Search Indexing

When you update an item in your catalog, the changes appear on the item's details page immediately after they are saved. However, search results, lists, and filters may take longer to reflect those changes.

This section explains how search indexing works, why delays occur, and what you can do when changes are not immediately visible.

## Catalog Database and Search Index

Actian Data Intelligence uses two systems to store and retrieve catalog data:

- **Catalog database:** The catalog database is the source of truth and stores the complete, authoritative version of your data.
- **Search index:** A separate index powers search, lists, and filters, enabling fast, feature-rich searching even across large catalogs. Because the index is updated asynchronously, changes may take some time to appear in search results. This behavior is known as *eventual consistency*.

| | Catalog Database | Search Index |
| --- | --- | --- |
| **What it holds** | The complete data for every item, including all properties, relationships, lineage, contacts, quality information, and other item information. | A selected subset of item data, organized for fast retrieval. |
| **Optimized for** | Showing everything about one item and how it connects to others. | Finding, filtering, and sorting across a large number of items. |
| **Used by** | Item's details pages and other views that require complete item information. | Search results, item lists, filters (facets), and sorting. |
| **Freshness** | Reflects changes immediately after they are saved. | Updates asynchronously after changes are saved. |

## Why Use a Separate Search Index?

The catalog database and search index serve different purposes.

**The catalog database is optimized for item relationships.** It provides complete information about items and their connections, including connected datasets, lineage between items, and linked glossary items. This information supports item's details pages, lineage views, and View 360. Searching across large numbers of items is less efficient in this type of database.

**The search index is optimized for finding items.** It organizes the data in advance, allowing the platform to find matching items quickly without examining each item individually.

The search index supports the following capabilities on large catalogs:

| Capability | Description |
| --- | --- |
| **Fast search across many items** | Finds matching items quickly using information organized in advance, without examining each item individually at query time. Search response time increases much more slowly than the number of items. |
| **Relevance ranking** | Ranks results by how closely they match the search query. Ranking considers factors such as the number of matching words and where they match. For example, a match in an item's name ranks higher than a match in one of its properties. |
| **Typo-tolerant search** | Allows Explorer to return relevant results even when search terms contain minor spelling errors or variations. |
| **Filters and facets** | Supports combining multiple filters (OR within a filter, AND across filters) and efficiently displaying result counts for each filter, even for large result sets. |
| **Sorting and pagination** | Allows lists containing thousands of items to be sorted and paginated without loading the full data for every item. |

**Why not use the catalog database for all these operations?**

1. **Different purposes and structures:** The catalog database is optimized for following relationships, while the search index is optimized for finding matches. Using one system for both purposes would compromise performance.

2. **Scalability:** Searching across large numbers of items becomes less efficient as the catalog grows. The search index helps maintain search performance as the catalog expands.

3. **Protecting database operations:** Search is one of the most frequent operations in the platform. Using a separate index prevents heavy search traffic from competing with other database operations, such as displaying item details and processing changes.

**The trade-off is data freshness.** Because the search index maintains a separate copy, it must be refreshed in the background after changes are saved. Search results may therefore be temporarily outdated.

The catalog database remains the source of truth and holds the latest saved data.

## How Search Indexing Works

Whether you edit a description, assign a contact, or link a glossary item, the following sequence applies:

1. **You save the change.** The change is saved to the catalog database, and the item's details page displays the updated data immediately.

2. **The change is queued for indexing.** The platform identifies that the item's indexed data needs to be updated.

3. **The index is updated in the background.** The platform sends the updated item data to the search index. No further action is required. Saving does not wait for indexing to complete, so indexing delays do not prevent you from continuing your work.

4. **The index publishes the update at its next refresh.** Updates are processed in batches and become searchable at regular refresh intervals, maintaining search performance even when many updates are received.

5. **Search results, lists, and filters reflect the change.** The item appears with its updated values in search results and lists, and is included in or excluded from filters as appropriate.

For a single edit, the delay between saving the change and seeing it reflected in search results is usually short.

### Indexing Delays During Bulk Operations

Operations that change many items at once generate multiple index updates. 

Examples include:

* Bulk editing in Studio, such as adding contacts, assigning curators, or managing properties across multiple items.
* Excel imports that update or create items.
* Scanner imports and synchronizations that add or update items from connections.
* API calls that update multiple items.
* Configuration changes that affect multiple items, such as policy assignments or property deletions.

Each affected item's search index entry must be refreshed. These updates are processed in the background alongside other operations in the tenant. As a result:

* Changes may be saved for all items before they appear in search results. Items are refreshed progressively, so some items may display updated values while others still show previous values.
* Larger operations take longer to index. The more items affected, the longer it may take for all changes to appear in search results.
* Updates become visible during refresh cycles rather than individually. During a large bulk operation, each refresh makes another group of updated items visible in search results.
* Lists, counts, and filters may be temporarily inconsistent with each other. For example, an item's details page may display an updated value, while the item still appears under its previous value in a filtered list.

!!! note
    The platform processes indexing updates progressively to maintain application performance during large operations. As a result, changes may take longer to appear in search results.

## Indexed and Non-Indexed Data

The search index includes only the data required for searching, filtering, and sorting.

### Indexed Data

In Studio, the search index includes the following data:

- Item names and descriptions
- Assigned contacts
- Source information
- Properties configured for searching or filtering

#### Property Configuration

A property is available for searching or filtering only if it is configured accordingly:

- **Use property values as search keyword:** Makes the property's values searchable.
- **Use property as a search filter:** Makes the property available as a filter in lists and search results.

If neither option is enabled, the property value is stored on the item but cannot be searched or used as a filter.

### Non-Indexed Data

Attachment contents are not indexed and cannot be searched.

## Reindexing Indicator in Studio

When a large number of updates are waiting to be indexed, Studio displays a **Reindexing…** indicator with a spinner in the top bar, next to the search bar.

Select or hover over the information icon next to the indicator to view the following message:

> Reindexing in progress. Some items may temporarily not appear in results. You can keep working, but we recommend waiting until it finishes before importing new items.

![Reindexing indicator in Studio](./images/reindexing-indicator.png)

### When the Indicator Appears and Disappears

- **When it appears:** The indicator appears when the indexing queue contains more than 1,000 pending updates. This typically occurs after a bulk edit, large import, scanner run, or configuration change affecting many items.
- **When it disappears:** The indicator disappears when the number of pending updates falls below the threshold.

### What the Indicator Means

While the indicator is displayed:

- Some items may be temporarily missing from search results and lists, or may still appear with their previous values.
- Item's details pages are not affected, and you can continue working.
- Wait until the indicator disappears before importing new items to allow the index to catch up.

!!! note
    The absence of the **Reindexing…** indicator does not mean there is no indexing delay. Below the threshold, the short indexing delay still applies, and recent changes may not yet be visible in search results.

## Troubleshooting Indexing Delays

Use the item's details page as a reference. It displays the latest saved data.

| Issue | Possible Cause | Recommended Action |
| --- | --- | --- |
| Studio displays **Reindexing…** in the top bar. | More than 1,000 updates are waiting to be indexed. | You can continue working, but some items may temporarily be missing from search results. Wait until the indicator disappears before importing new items. |
| The item's details page shows the updated value, but search results or lists still show the previous value. | The search index has not yet been updated. | Wait briefly and refresh the search results or list. |
| Only some items show updated values in a filtered list after a bulk operation or configuration change. | Indexing updates are being processed progressively. | Allow time for indexing to complete, then check again. |
| A newly created item does not appear in search results. | The item's search index entry has not yet been created. | Open the item from where you created it, or wait briefly and search again. |
| A deleted item still appears in a list. | The item's search index entry has not yet been removed. | Wait briefly and refresh the list. The item is already deleted from the catalog database. |
| A filter or facet displays outdated values after a configuration change. | The search index has not yet processed all updates. | Wait and refresh the results before assuming the change failed. |
| The item's details page still shows the previous value. | The change may not have been saved successfully. | Check for error messages and retry the change if necessary. |

!!! tip "Practical Tips"
    - After a large bulk edit, import, or configuration change, allow time for indexing before verifying results in lists, filters, or counts. Check one or two items on their details pages first.
    - If you need to verify the outcome of several large changes, verify each change before starting the next.
    - If you build a report or automation that relies on search results, account for a short delay after changes.
    - Review the results of a bulk operation using its completion notification, when available, rather than relying on search results.

## Frequently Asked Questions

**1. Is my data lost if it does not appear in search results?**

No. The change is saved as soon as it is confirmed. Only the search index is out of date, and it catches up automatically.

**2. Does the delay affect the item's details page?**

No. Details pages read information from the catalog database and display the latest saved data.

**3. Does the indexing delay affect other users?**

The delay depends on the index, not on the user. All users experience the same behavior in search results and lists. Permissions are not affected.

**4. How long does indexing take?**

Individual changes usually appear in search results after a short delay. Bulk operations may take longer, depending on the number of affected items.

**5. My search results have not updated for a long time. What should I do?**

First, open the item's details page and verify that the change was saved.

If the details page shows the updated data but search results remain outdated longer than expected for the size of the operation, contact Actian Support with the following information:

- Item name
- Time of the change
- Description of the operation, such as a single edit, bulk edit, import, scanner run, or configuration change.

**6. Does this apply to the API?**

Changes made through the API are saved in the catalog database immediately, like other changes. Search and list queries read from the index and are subject to the same delay.
