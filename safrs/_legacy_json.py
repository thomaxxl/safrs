"""Read JSON values written by SAFRS 3.2's SQLAlchemy PickleType.

Use the standard library disassembler solely to tokenize bytes. Never invoke
a pickle loader, resolve a name, instantiate a user type or call a reducer.
"""

from io import BytesIO
import math
import pickletools
from typing import Any


_MAX_BYTES = 16 * 1024 * 1024
_MAX_DEPTH = 100
_MAX_OPS = 1_000_000
_SCALARS = {
    "UNICODE", "BINUNICODE", "SHORT_BINUNICODE", "BINUNICODE8",
    "INT", "BININT", "BININT1", "BININT2", "LONG", "LONG1", "LONG4",
    "FLOAT", "BINFLOAT",
}
_LITERALS = {"NONE": None, "NEWTRUE": True, "NEWFALSE": False}


def _validate_tree(root: Any) -> None:
    # Memo references may form cycles or small graphs that expand enormously
    # during JSON serialization. Charge every occurrence, including keys.
    remaining = _MAX_BYTES
    nodes = _MAX_OPS

    def visit(value: Any, depth: int) -> None:
        nonlocal remaining, nodes
        nodes -= 1
        if depth > _MAX_DEPTH or nodes < 0:
            raise ValueError
        if isinstance(value, dict):
            for key, child in value.items():
                visit(key, depth + 1)
                visit(child, depth + 1)
        elif isinstance(value, list):
            for child in value:
                visit(child, depth + 1)
        elif isinstance(value, str):
            remaining -= len(value)
        elif isinstance(value, int):
            remaining -= value.bit_length() // 3 + 1
        if remaining < 0:
            raise ValueError

    visit(root, 0)


def _decode(data: bytes) -> Any:
    if len(data) > _MAX_BYTES:
        raise ValueError
    stream = BytesIO(data)
    stack: list[Any] = []
    parents: list[list[Any]] = []
    memo: list[Any] = []
    frame_end = 0
    for count, (op, arg, pos) in enumerate(pickletools.genops(stream)):
        name = op.name
        if count >= _MAX_OPS or (pos < frame_end and stream.tell() > frame_end):
            raise ValueError
        if name == "PROTO":
            if pos or not 2 <= arg <= 5:
                raise ValueError
        elif name == "FRAME":
            frame_end = stream.tell() + arg
            if frame_end > len(data):
                raise ValueError
        elif name in _SCALARS:
            if isinstance(arg, float) and not math.isfinite(arg):
                raise ValueError
            # Keep integers serializable within Python's default 4300 digits.
            if isinstance(arg, int) and arg.bit_length() > 14_280:
                raise ValueError
            stack.append(arg)
        elif name in _LITERALS:
            stack.append(_LITERALS[name])
        elif name in {"EMPTY_DICT", "EMPTY_LIST"}:
            stack.append({} if name == "EMPTY_DICT" else [])
        elif name == "MARK":
            if len(parents) >= _MAX_DEPTH:
                raise ValueError
            parents.append(stack)
            stack = []
        elif name in {"LIST", "DICT", "APPENDS", "SETITEMS", "APPEND", "SETITEM"}:
            if name == "APPEND":
                items = [stack.pop()]
            elif name == "SETITEM":
                value = stack.pop()
                items = [stack.pop(), value]
            else:
                items, stack = stack, parents.pop()
                if name in {"LIST", "DICT"}:
                    stack.append([] if name == "LIST" else {})
            target = stack[-1]
            if name in {"LIST", "APPEND", "APPENDS"}:
                if not isinstance(target, list):
                    raise ValueError
                target.extend(items)
            else:
                if not isinstance(target, dict) or len(items) % 2:
                    raise ValueError
                for i in range(0, len(items), 2):
                    key = items[i]
                    if not isinstance(key, str) or key in target:
                        raise ValueError
                    target[key] = items[i + 1]
        elif name in {"MEMOIZE", "PUT", "BINPUT", "LONG_BINPUT"}:
            if name != "MEMOIZE" and arg != len(memo):
                raise ValueError
            memo.append(stack[-1])
        elif name in {"GET", "BINGET", "LONG_BINGET"}:
            if arg < 0:
                raise ValueError
            stack.append(memo[arg])
        elif name == "STOP":
            if parents or len(stack) != 1 or stream.tell() != len(data):
                raise ValueError
            _validate_tree(stack[0])
            return stack[0]
        else:
            raise ValueError
    raise ValueError


def read_legacy_json(data: bytes) -> Any:
    try:
        return _decode(data)
    except (ValueError, IndexError, OverflowError, TypeError):
        raise ValueError("Invalid or unsupported legacy JSONType value") from None
