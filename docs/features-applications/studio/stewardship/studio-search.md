# Searching and Filtering in Studio

## Understanding the “Catalog” Section

The Catalog section of the Studio lists all items contained in Actian Data Intelligence. 

This display is split into three sections:

* The filters on the left
* The list of all items in the center
* An overview screen on the right, whenever an item is selected.

By clicking on an item in the list, you’ll be redirected to its detailed page, and will then be able to access all information regarding it. 

![](./images/studio-search.png)

## Using the Search Engine

The search engine works in a way similar to Internet search engines. 

For each item in the Catalog, Studio indexes the following information: 

* Name
* Description
* Assigned Contact
* Source information (name, description, some property values)
* Any property that has been flagged as “Use in Search Queries”

All of this information is taken into account in the search algorithm to determine whether or not an item is relevant in the context of the current search query. 

You can search the catalog by combining: 

* The search bar
* The filters

## Using the Search Bar

The search bar is split into two sections: 

* the search scope
* the text input

### The Search Scope

Similar to what can be found on e-commerce websites, the search scope will allow you to restrict your search to only certain types of items; this allows Data Stewards to focus only on items that are directly relevant to them. 

After selecting the Scope, you are then able to add filters to refine the list of items.  

Once selected, the scope doesn’t change when you update your search; that way, you don’t have to select the same filters again. 

You can restrict your search to one of four scopes: 

* Default: Datasets, Visualizations, Data Processes, and Custom Items
* Assets: Datasets, Visualizations and Data Processes
* Glossary: Glossary Items
* All Items

### The Search Bar

Type in one or more keywords in the search bar and hit “Enter” on your keyboard. You can also view all items in your scope by emptying the input zone. 

## Sorting the Results

On the results page, you can use the **Sort by** menu to sort the search results.

The following sorting options are available:

* **Relevance**: Displays items that best match your search terms. This option is available only when a search query is entered. If two results have the same relevance, they are sorted alphabetically.
* **Popularity**: Displays the most frequently used assets first, based on catalog-wide activity such as item views and favorites.
* **Name ASC**: Sorts items alphabetically in ascending order.
* **Name DESC**: Sorts items alphabetically in descending order.
* **Update date ASC**: Sorts items by update date from oldest to newest.
* **Update date DESC**: Sorts items by update date from newest to oldest.

When you browse the catalog without entering a search query, **Popularity** is the default sorting option. When you enter a search query, **Relevance** is the default sorting option. You can change the sorting option at any time using the **Sort by** menu.

## Filter Your Searches in Studio

Find the filters in the Catalog section of Studio.

### Filter Behavior

Several values are selected:

* Within the same filter, corresponds to a search using a logical OR between these values. 
* In different filters, corresponds to a search using a logical AND.

#### Visibility & Dynamic Filters

* Default filters are proposed.
* Others, based on properties during metamodel configurations, can be activated.
* Only the filters relevant to the current search are displayed, the others are hidden.

The selected filters and their values are displayed above the list of results. You can remove them one by one or click on "Clear all filters" to reset the search.

### Filter Empty Values

For each filter, you can select "Include empty values".

This option allows finding Items for which the selected attribute (contact, property, etc.) is not completed, whether this attribute exists in the related Item Type template or not.

### Default Filter Types
 
| Filter Type   | Description  |
|---------------|--------------|
| Completion level  | This filter allows you to search for items according to their level of completion. |
| Item | This filter allows you to select one or more types of items from the catalog. Native item types and custom item types are available here. |
| Item Lifecycle Event | This filter allows you to retrieve items from the catalog based on events in their lifecycle.<br/>Select the required event type and then select a time period for that event.<br/>The following event types are available:<br/>- **Import date**: The date the item was imported into the catalog.<br/>- **Removal date**: The date the item was deleted from the source system. Items deleted from the source system are flagged as orphan items. For more information about orphan items, see [Orphan Item](../../../getting-started/definitions.md#orphan-item). |
| Contacts | This filter allows you to search for items based on the contacts associated with them.<br/>Type the first few characters of a contact's first name, last name, or email, then select the contact from the suggested list for your search.<br/>The contact you are looking for must therefore be registered in the catalog beforehand. |
| Access request policy | This filter allows you to search for items based on their associated access request policy. |
| Stage | This filter allows you to search for items based on one or more lifecycle stages. |
| Connections | This "faceted" type of filter allows you to select items from one or more connections using checkboxes. Only connections for which at least one item has been imported are displayed. |
| Data Source | This filter allows you to select items from one or more data sources. Only data sources with at least one imported item are displayed. |
| Orphan Items | This filter allows you to display items deleted from a connection and still present in the catalog. |
| Quality Status | This filter is used to display datasets according to their quality status:<br/>- Passed (each quality test passed since the last execution of the tests)<br/>- Warning (at least one test status is "Warning" since the last execution)<br/>- Failed (at least one test failed during the last execution)<br/>This filter is displayed if the catalog is synchronized with one of your data quality management tools only. |
| Personally Identifiable Information| This filter displays the fields for which the Personally Identifiable Information property has been filled in (Yes/No). |
| Implemented | This filter allows you to display only the glossary and custom items that are used to define or classify other items in the catalog. |
| Bot-powered suggestions | This filter displays only Fields for which a suggestion has been generated. These are Fields likely to contain personal data and not yet tagged as such. |
| User suggestions | This filter displays only those objects for which a user's suggestion is pending. |

### Add Filters by Property

All properties for which the "Use as filter" option has been enabled in the Catalog Design section are displayed dynamically as search filters.

Depending on the type of property, the user interface can be of two types:

* Properties from a custom item: The corresponding filters are displayed as a search field.
* Other properties: The corresponding filters are displayed as checkboxes. Only the values currently used in the catalog are proposed.

In any case, you can select one or more values of the same property to apply a filter.

For more information about Actian Data Intelligence query language, see [Actian Data Intelligence Query Language](../../cross-application-features/query-language.md).

For more information about indexing delays and how they affect search results and filters, see [Understanding Search Indexing](../../cross-application-features/search-indexing.md).