# Requests and queries

## Map a relationship once

Both [Flask](https://github.com/thomaxxl/safrs/wiki/API-Creation) and [FastAPI](https://github.com/thomaxxl/safrs/wiki/Quickstart-FastAPI) quickstarts already define `User` with table `Users`. In Flask, set `Base = db.Model`. In FastAPI, keep the existing `Base`. Add the following after `User` and before table creation or exposure.

```python
from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship


class Book(SAFRSBase, Base):
    __tablename__ = "Books"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("Users.id"), nullable=True)
    owner = relationship("User", back_populates="books")


User.books = relationship("Book", back_populates="owner", order_by=Book.id)
```

Call `api.expose_object(Book)` next to `api.expose_object(User)`. Configure access before registering. Use migrations for persistent databases. Check visibility and writability of `owner_id` separately from `owner`.

If `books` must stay private for all callers, set `exclude_rels = ["books"]` on `User` or `User.books.property.expose = False` before registration. Verify the relationship URL, includes and the reverse direction. For caller-specific visibility, check [access rules](access-and-writes.md).

If a membership has its own role, dates or status that clients must manage, consider exposing the association as a resource with relationships to both ends. Preserve a stable identity for each membership.

## Choose a request by what the user sees

A list of users with a preview of up to two book titles per user can use one request.

```http
GET /api/Users/?sort=id&page[limit]=10&include=books&page[books][limit]=2&fields[User]=name,books&fields[Book]=title
```

- Match each user's `relationships.books.data` identifiers by `(type, id)` to resources in `included` or primary `data`. A shared resource can appear once. Array positions carry no such guarantee.
- Use the exact property names for nested paths, e.g. `include=books.owner`. Check each edge for exposure and read access. An empty linkage without a requested include is inconclusive.
- The relationship limit applies per parent. Use `page[books][offset]` for its own offset. Check the relationship's ordering before promising the “latest two”. Sorting users changes the parent order.
- Sparse fieldsets use the resource type. In strict mode, include `books` in `fields[User]` for the linkage even when `include=books` loads book details. An empty fieldset omits all attributes and relationships of that type. Use field permissions for sensitive data.

A sortable tab needs its own request and navigation.

```http
GET /api/Users/1/books?sort=title,id&page[offset]=0&page[limit]=20
```

In strict mode, follow `relationships.books.links.related` for full records and `relationships.books.links.self` for identifiers at `/api/Users/1/relationships/books`. In legacy mode the self link serves full records.

Use a unique tie breaker and one paging convention. `page[number]=1&page[size]=20` also requests the first page. Follow `links.next` until absent, resolving relative URLs against the API origin. Test filters and sorting on the actual relationship and adapter.

Count `data` entries for page length. On the main collection and FastAPI to-many routes, `meta.count` and `meta.total` describe all visible matches. For an ordinary Flask relationship list both can equal this page's length even when a next link exists. Flask dynamic relationships and registry-backed SQL queries can give the full matching count.

If `links.next` is missing despite more visible matches, inspect the raw response and repeat with an explicit next offset and the same sort, filters and caller. Check whether a client discarded the links or a custom hook sliced the query early.

## Let SAFRS apply visibility and paging

```http
GET /api/Users/?filter[name]=Ada,Lin&sort=name,id
```

With the default strategy, comma-separated values match any listed value. Different fields combine with AND. For comparisons use a URL-encoded `filter` value such as `{"name":"id","op":"ge","val":1}`. A nonempty `filter` takes precedence over bracket filters. Use readable, filterable mapped columns or `id`. Avoid assuming support for dotted keys such as `filter[books.title]`.

A custom class method `filter` or `_s_filter` must declare every resource field it inspects with `@jsonapi_filter_fields("name")` or the appropriate field list under `@classmethod`. A custom `filter` changes the meaning of `filter=`. Return a composable, unpaginated query. Apply mandatory row restrictions in `_s_query_scope` even if the caller omits filters. For a computed value that must support sorting and filtering, consider a mapped SQL expression or a view.

See [relationships and includes](https://github.com/thomaxxl/safrs/wiki/Relationships-and-Includes), [filtering](https://github.com/thomaxxl/safrs/wiki/JsonApi-filtering) and [sorting, pagination and fieldsets](https://github.com/thomaxxl/safrs/wiki/Sorting-Pagination-and-Sparse-Fieldsets).
