"""Authorization invariants for the registry, Flask hooks and ORM relationships."""
from types import SimpleNamespace

import pytest
from flask import Flask
from sqlalchemy import Column, ForeignKey, Integer, MetaData, String, Table, create_engine, select
from sqlalchemy.orm import Session, declarative_base, relationship

from safrs import AuthContext, AuthorizationRegistry, SAFRSBase
from safrs.base import run_instance_access_check
from safrs.errors import NotFoundError, UnAuthorizedError, ValidationError
from safrs.jsonapi import SAFRSRestRelationshipAPI


def test_registration_is_atomic_and_metadata_is_bound_once():
    registry = AuthorizationRegistry()
    with pytest.raises(RuntimeError, match="not bound"):
        _ = registry.table
    with pytest.raises(RuntimeError, match="Bind"):
        registry.freeze()
    metadata = MetaData()
    table = registry.bind(metadata)
    assert registry.bind(metadata) is table
    assert AuthorizationRegistry(metadata=metadata).table is table
    with pytest.raises(RuntimeError, match="metadata"):
        registry.bind(MetaData())
    broken = MetaData()
    Table(registry.table_name, broken, Column("id", Integer, primary_key=True))
    with pytest.raises(RuntimeError, match="missing columns"):
        AuthorizationRegistry(metadata=broken)

    base = declarative_base()

    class First(base):
        __tablename__ = "policy_first"
        id = Column(Integer, primary_key=True)

    class Second(base):
        __tablename__ = "policy_second"
        id = Column(Integer, primary_key=True)

    with pytest.raises(TypeError, match="mapped classes"):
        registry.register(object, key="first")
    with pytest.raises(ValueError, match="non-empty"):
        registry.register(First, key="  ")
    with pytest.raises(TypeError, match="tenant_column"):
        registry.register(First, key="first", tenant_column=Second.id)
    assert registry.registrations == {}
    registry.register(First, key=" first ")
    with pytest.raises(ValueError, match="already registered"):
        registry.register(First, key="second")
    with pytest.raises(ValueError, match="Duplicate"):
        registry.register(Second, key="first")
    with pytest.raises(KeyError):
        registry.object_key(Second, 1)
    assert registry.registrations == {First: "first"}


@pytest.mark.parametrize("options", [{"max_subjects": 0}, {"table_name": "a.b"}])
def test_invalid_registry_configuration(options):
    with pytest.raises(ValueError):
        AuthorizationRegistry(**options)


def test_principal_boundaries_and_normalization():
    registry = AuthorizationRegistry(max_subjects=2)
    scope = "x" * 255
    assert registry.validate_context(AuthContext(scope, (" a ", "b", "a"))) == AuthContext(scope, ("a", "b"))
    for context in [object(), AuthContext(scope, "a"), AuthContext(scope, b"a")]:
        with pytest.raises(TypeError):
            registry.validate_context(context)
    for context in [AuthContext(" ", ("a",)), AuthContext(scope, (" ",)), AuthContext(scope, (scope + "x",))]:
        with pytest.raises(ValueError):
            registry.validate_context(context)
    with pytest.raises(UnAuthorizedError):
        registry.validate_context(AuthContext(scope, ("a", "b", "c")))


@pytest.fixture
def tenant_store():
    base = declarative_base()

    class Entry(base):
        __tablename__ = "policy_entries"
        id = Column(Integer, primary_key=True)
        tenant = Column(Integer, nullable=False)
        label = Column(String)

    registry = AuthorizationRegistry(metadata=base.metadata)
    registry.register(Entry, key="entry", tenant_column=Entry.tenant)
    engine = create_engine("sqlite://")
    base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Entry(id=1, tenant=3), Entry(id=2, tenant=4)])
        session.commit()
        yield session, registry, Entry
    engine.dispose()


def test_invalid_grants_leave_no_rows(tenant_store):
    session, registry, model = tenant_store
    grant = dict(Model=model, action="read", scope_key="site", subject_key="alice")
    for patch in [
        dict(scope_key=" "), dict(subject_key=""), dict(action="missing"),
        dict(action="delete", field="label"), dict(action="create", object_id=1),
        dict(object_id=1), dict(object_id=1, tenant_id="bad"), dict(object_id=1, tenant_id="4"),
    ]:
        with pytest.raises(ValueError):
            registry.grant(session, **(grant | patch))
    for patch in [dict(field="unknown"), dict(object_id="bad")]:
        with pytest.raises(ValidationError):
            registry.grant(session, **(grant | patch))
    with pytest.raises(ValueError):
        registry.revoke(session, **(grant | dict(subject_key=" ")))
    session.commit()
    assert session.execute(select(registry.table)).all() == []


def test_grant_revoke_rollback_and_tenant_isolation(tenant_store):
    session, registry, model = tenant_store
    grant = dict(Model=model, action="read", scope_key="site", subject_key="alice")
    context = AuthContext("site", ("alice",), "3")
    query = session.query(model)

    def ids(principal):
        return [row.id for row in registry.scope_query(principal, model, query)]

    assert registry.grant(session, **grant)
    assert not registry.grant(session, **grant)
    assert ids(context) == [1]
    session.rollback()
    assert ids(context) == []
    assert registry.grant(session, **grant)
    session.commit()
    assert ids(AuthContext("site", ("alice",), "4")) == [2]
    assert ids(AuthContext("elsewhere", ("alice",), "3")) == []
    assert ids(AuthContext("site", (), "3")) == []
    for tenant in [None, "bad"]:
        with pytest.raises(UnAuthorizedError):
            ids(AuthContext("site", ("alice",), tenant))
    for value in [query.limit(1), query.offset(1), query.all()]:
        with pytest.raises(UnAuthorizedError):
            registry.scope_query(context, model, value)
    assert registry.revoke(session, **grant) == 1
    assert ids(context) == []
    session.rollback()
    assert ids(context) == [1]
    assert registry.revoke(session, **grant) == 1
    assert registry.revoke(session, **grant) == 0
    session.commit()
    assert ids(context) == []


@pytest.mark.parametrize("policy", ["instance", "response", "decorator"])
@pytest.mark.parametrize("error", [NotFoundError, RuntimeError])
def test_failed_policy_is_never_cached_as_success(policy, error):
    app = Flask(__name__)
    calls = []

    class Record:
        jsonapi_id = "one/two"
        _s_object_id = "record_id"

    def reject(*args, **kwargs):
        calls.append(kwargs)
        raise error("policy unavailable")

    def decorate(view):
        assert view.__name__ == "patch"
        return reject

    row = Record()
    if policy == "instance":
        row._s_check_instance_access = reject
    elif policy == "response":
        app.extensions["safrs_api"] = SimpleNamespace(_response_authorizers={Record: [reject]})
    else:
        app.extensions["safrs_api"] = SimpleNamespace(_model_method_decorators={Record: {"patch": [decorate]}})
    action = "link" if policy == "decorator" else "read"
    with app.test_request_context():
        assert run_instance_access_check(Record, row, action, quiet=True) is False
        with pytest.raises(NotFoundError if error is NotFoundError else UnAuthorizedError):
            run_instance_access_check(Record, row, action)
        assert len(calls) == 2
        if policy == "decorator":
            assert calls == [{"record_id": "one%2Ftwo"}] * 2


def test_read_cache_is_scoped_to_action_and_request():
    app = Flask(__name__)
    calls = []

    class Record:
        jsonapi_id = "1"

        def _s_check_instance_access(self, action):
            calls.append(action)
            return action == "read"

    row = Record()
    for _ in range(2):
        with app.test_request_context():
            assert run_instance_access_check(Record, row)
            assert run_instance_access_check(Record, row)
            assert not run_instance_access_check(Record, row, "unlink", quiet=True)
    assert calls == ["read", "unlink"] * 2


@pytest.mark.parametrize("nullable", [False, True])
def test_relationship_pair_fallback_checks_every_foreign_key(nullable):
    metadata = MetaData()
    parent = Table("parent", metadata, Column("id", Integer, primary_key=True))
    child = Table("child", metadata, Column("id", Integer, primary_key=True),
                  Column("owner", ForeignKey(parent.c.id), nullable=nullable))
    for pair in [(child.c.owner, parent.c.id), (parent.c.id, child.c.owner)]:
        rel = SimpleNamespace(direction="ONETOMANY", mapper=SimpleNamespace(tables=[child]),
                              synchronize_pairs=[None, (parent.c.id,), pair], local_remote_pairs=[pair])
        assert SAFRSRestRelationshipAPI._disassociation_is_safe(rel) is nullable
        rel.local_remote_pairs.append((parent.c.id, child.c.id))
        assert not SAFRSRestRelationshipAPI._disassociation_is_safe(rel)


def test_cascade_checks_scalar_and_collection_descendants_before_deletion():
    base = declarative_base()
    checked = []

    class Folder(SAFRSBase, base):
        __tablename__ = "policy_folder"
        id = Column(Integer, primary_key=True)
        notes = relationship("Note", cascade="all, delete-orphan")

    class Note(SAFRSBase, base):
        __tablename__ = "policy_note"
        id = Column(Integer, primary_key=True)
        folder_id = Column(ForeignKey(Folder.id))
        attachment = relationship("Attachment", cascade="all, delete-orphan", uselist=False)

    class Attachment(SAFRSBase, base):
        __tablename__ = "policy_attachment"
        id = Column(Integer, primary_key=True)
        note_id = Column(ForeignKey(Note.id))

        def _s_check_instance_access(self, action):
            checked.append((self.id, action))
            return self.id != 2

    folder = Folder(id=1)
    folder.notes = [Note(id=1), Note(id=2), Note(id=3)]
    folder.notes[1].attachment = Attachment(id=1)
    folder.notes[2].attachment = Attachment(id=2)
    Folder._s_validate_cascade_delete_methods()
    with pytest.raises(UnAuthorizedError):
        Folder._s_validate_cascade_delete_methods(folder)
    assert checked == [(1, "cascade_delete"), (2, "cascade_delete")]


def test_tenant_creation_requires_matching_values_and_all_field_grants(tenant_store):
    session, registry, model = tenant_store
    context = AuthContext("site", ("alice",), "3")
    grant = dict(Model=model, action="create", scope_key="site", subject_key="alice")
    fields = ("tenant", "label")
    values = {"tenant": 3, "label": "title"}
    for field in (None, "tenant", "label"):
        with pytest.raises(UnAuthorizedError):
            registry.require_create(session, context, model, fields, values)
        assert registry.grant(session, field=field, **grant)
    registry.require_create(session, context, model, fields, values)
    for submitted in (None, {}, {"tenant": "bad"}, {"tenant": 4}):
        with pytest.raises(UnAuthorizedError):
            registry.require_create(session, context, model, fields, submitted)
    with pytest.raises(UnAuthorizedError):
        registry.require_create(session, None, model, fields, values)
    with pytest.raises(ValueError):
        registry.predicate(context, model, "create")
    row = session.get(model, 1)
    with pytest.raises(ValueError):
        registry.require(session, context, row, "create")
    for field in (None, "tenant"):
        registry.grant(session, **(grant | dict(action="update", field=field)))
    registry.require(session, context, row, "update")
    with pytest.raises(UnAuthorizedError) as denied:
        registry.require(session, context, row, "update", fields=["tenant"])
    assert denied.value.status_code == 403
    assert "immutable" not in denied.value.message
    session.expire_all()
    assert session.get(model, 1).tenant == 3
    assert registry.readable_fields(session, None, model, [row]) == {registry.object_key(model, row): frozenset()}
    assert registry.readable_fields(session, context, model, []) == {}


def test_model_exposure_configuration_and_instance_hooks_are_isolated():
    from safrs.model_config import SAFRSModelConfig

    class Parent(SAFRSBase):
        __safrs_config__ = SAFRSModelConfig(expose=False, hooks={"normalize": str.lower})

    class Child(Parent):
        class SAFRSConfig:
            upsert = False

    first, second = object.__new__(Child), object.__new__(Child)
    assert not Child._s_expose
    assert not Child._s_upsert
    assert Parent._s_upsert
    assert first._s_get_hook("missing") is None
    first._s_set_hook("normalize", str.upper)
    first._s_set_hook("clean", str.strip)
    assert first._s_get_hook("normalize")("x") == "X"
    assert first._s_get_hook("clean")(" x ") == "x"
    assert second._s_get_hook("normalize")("X") == "x"
    assert second._s_get_hook("clean") is None


def test_relationship_decorators_only_cache_success_and_write_policy_fails_closed():
    from safrs.base import check_relationship_write_permission, run_relationship_read_access_check

    calls = []

    def authorize(view):
        def checked():
            calls.append(view.__name__)
            if len(calls) == 1:
                raise UnAuthorizedError("blocked")
            return view()
        return checked

    def broken(name, mode):
        raise RuntimeError("unavailable")

    relation = SimpleNamespace(decorators=[authorize])
    with Flask(__name__).test_request_context():
        with pytest.raises(UnAuthorizedError):
            run_relationship_read_access_check(relation)
        run_relationship_read_access_check(relation)
        run_relationship_read_access_check(relation)
        assert calls == ["get", "get"]
        with pytest.raises(UnAuthorizedError):
            check_relationship_write_permission(SimpleNamespace(_s_check_perm=broken), "children")


@pytest.mark.parametrize("stage", ["parser", "validator"])
@pytest.mark.parametrize("error", [TypeError, ValueError, ValidationError])
def test_attribute_hook_rejections_are_normalized(stage, error):
    failure = error("rejected")

    def reject(value):
        raise failure

    method = getattr(SAFRSBase, f"_s_run_jsonapi_attr_{stage}")
    with pytest.raises(ValidationError) as caught:
        method("title", SimpleNamespace(**{stage: reject}), "bad input")
    if error is ValidationError:
        assert caught.value is failure
    else:
        assert caught.value.__cause__ is failure
