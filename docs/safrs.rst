SAFRS package
=============

.. py:module:: safrs

Install the base package for Flask or the ``fastapi`` extra for both adapters.
Define your SQLAlchemy models first, then expose only the resources meant to
be public. Apply access policies before serving requests.

.. py:class:: SAFRSBase

   Mixin for mapped models. Put it before the SQLAlchemy base in the class
   declaration. Use ``__tablename__`` for the table name and declare a primary key.

.. py:class:: SafrsApi

   Flask adapter. Initialize Flask-SQLAlchemy before constructing the API.
   Register models inside the application context.

   .. code-block:: python

      with app.app_context():
          api = SafrsApi(app, app_db=db, prefix="/api")
          api.expose_object(User)

.. py:class:: safrs.fastapi.SafrsFastAPI

   Experimental FastAPI adapter. Pass a synchronous session factory to
   give each request its own SQLAlchemy session.

   .. code-block:: python

      from safrs.fastapi import SafrsFastAPI

      api = SafrsFastAPI(app, prefix="/api", session_factory=Session)
      api.expose_object(User)

.. py:function:: current_session()

   Retrieve the SQLAlchemy session for the active SAFRS request.

.. py:decorator:: jsonapi_attr

   Expose a computed attribute. A getter without a setter is read-only.

.. py:decorator:: jsonapi_rpc

   Expose a method on a resource or collection. Set the allowed HTTP methods
   explicitly. See :doc:`api_methods`.

Both adapters default to ``jsonapi_mode="legacy"``. See the
`mode guide <https://github.com/thomaxxl/safrs/wiki/Compatibility>`_
before enabling strict relationship replacement.
