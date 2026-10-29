"""Strict, scalar-preserving JSON oracle for HTTP witnesses, independent of Swift.

Numbers compare by exact decimal mathematics; object order and negative-zero
spelling are not promised by the adapter. JSON kinds and decoded keys are exact.
"""
import decimal
import json


def _reject_constant(token):
    raise ValueError('Non-JSON numeric constant: ' + token)


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate decoded JSON member')
        result[key] = value
    return result


def _identity(value):
    kind = type(value)
    if value is None:
        return ('null',)
    if kind is bool:
        return ('boolean', value)
    if kind in (decimal.Decimal, int):
        number = decimal.Decimal(value)
        if not number.is_finite():
            raise ValueError('Nonfinite JSON number')
        return ('number', number)
    if kind is str:
        value.encode('utf-8', errors='strict')  # Reject unpaired surrogate scalars.
        return ('string', value)
    if kind is list:
        return ('array', tuple(_identity(item) for item in value))
    if kind is dict:
        return ('object', tuple(sorted((_identity(k), _identity(v)) for k, v in value.items())))
    raise ValueError('Unsupported oracle value kind: ' + kind.__name__)


def exact(data):
    value = json.loads(data.decode('utf-8', errors='strict'),
                       parse_int=decimal.Decimal, parse_float=decimal.Decimal,
                       parse_constant=_reject_constant, object_pairs_hook=_object)
    _identity(value)
    return value


def equivalent(left, right):
    return _identity(left) == _identity(right)
