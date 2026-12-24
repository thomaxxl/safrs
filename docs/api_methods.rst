API methods
===========

.. py:module:: safrs.api_methods

These helpers are model methods. Attach a helper to a compatible model
before exposing the model. Review its access rules and database support.
The helpers below use POST. Send arguments inside ``meta.args``.

.. code-block:: python

   from safrs.api_methods import search

   class User(SAFRSBase, db.Model):
       __tablename__ = "Users"
       id = db.Column(db.Integer, primary_key=True)
       name = db.Column(db.String)
       search = search

For a collection exposed at ``/api/Users/``, send a POST request to
``/api/Users/search`` with a JSON body such as
``{"meta":{"args":{"query":"Ada"}}}``.

.. py:function:: search(**kwargs)

   Match the supplied ``query`` against searchable columns. A value like
   ``name:Ada`` limits the search to one column.

.. py:function:: startswith(**kwargs)

   Supply a column and a prefix to filter matching rows.

.. py:function:: re_search(**kwargs)

   Search filterable columns using the database's regular expression operator.

.. py:function:: lookup_re_mysql(**kwargs)

   Supply column names and regular expressions for a MySQL lookup.

.. py:function:: duplicate(self)

   Copy the selected instance with a new identifier. Restrict access to
   callers permitted to create a copy.

See the `RPC guide <https://github.com/thomaxxl/safrs/wiki/RPC>`_
for custom operations and response types.
