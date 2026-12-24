# Exposing an existing database

Map the tables you want to expose with SQLAlchemy. Give each exposed model a stable
primary key, add `SAFRSBase`, and register the model with the adapter. Review the
relationships and access rules before exposing related records.

See [Exposing existing databases](https://github.com/thomaxxl/safrs/wiki/Exposing-Existing-Databases)
for a walkthrough and [access control](https://github.com/thomaxxl/safrs/wiki/Access-Control)
for row, field and relationship policies.
