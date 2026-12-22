"""Pure host-side data access planner; no I/O, CPU mutation or hardware timing."""
from dataclasses import dataclass
from enum import Enum

LIMIT = 1 << 20

class RouteError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

class Kind(str, Enum):
    ROM = 'ROM'
    RAM = 'RAM'
    MMIO = 'MMIO'

@dataclass(frozen=True)
class Region:
    name: str
    start: int
    stop: int  # exclusive
    kind: Kind
    read_widths: frozenset[int]
    write_widths: frozenset[int]
    word_aligned: bool  # explicit fixture policy, not CPU16 alignment law

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise RouteError('region_name')
        if type(self.start) is not int or type(self.stop) is not int or not 0 <= self.start < self.stop <= LIMIT:
            raise RouteError('region_range')
        if not isinstance(self.kind, Kind) or type(self.word_aligned) is not bool:
            raise RouteError('region_policy')
        for widths in (self.read_widths, self.write_widths):
            if type(widths) is not frozenset or any(type(w) is not int or w not in (1, 2) for w in widths):
                raise RouteError('region_width')
        if not (self.read_widths or self.write_widths):
            raise RouteError('region_inaccessible')
        if self.kind is Kind.ROM and self.write_widths:
            raise RouteError('rom_write_policy')

@dataclass(frozen=True)
class Access:
    address: int
    width: int
    operation: str
    value: int | None = None

@dataclass(frozen=True)
class Route:
    region: str
    kind: Kind
    address: int
    offset: int
    width: int
    operation: str
    value: int | None
    # Logical byte addresses, not physical bus beats.
    byte_addresses: tuple[int, ...]
    write_bytes: bytes | None

@dataclass(frozen=True)
class AddressMap:
    regions: tuple[Region, ...]

    def __post_init__(self):
        rs = tuple(self.regions)
        if any(not isinstance(r, Region) for r in rs):
            raise RouteError('region_type')
        if len({r.name for r in rs}) != len(rs):
            raise RouteError('duplicate_region')
        rs = tuple(sorted(rs, key=lambda r: r.start))
        if any(a.stop > b.start for a,b in zip(rs, rs[1:])):
            raise RouteError('overlap')
        object.__setattr__(self, 'regions', rs)

    def route(self, a: Access) -> Route:
        if not isinstance(a, Access):
            raise RouteError('access_type')
        if type(a.address) is not int or not 0 <= a.address < LIMIT:
            raise RouteError('address')
        if type(a.width) is not int or a.width not in (1,2):
            raise RouteError('width')
        if a.operation not in ('read','write'):
            raise RouteError('operation')
        if a.operation == 'read':
            if a.value is not None:
                raise RouteError('read_value')
        elif type(a.value) is not int or not 0 <= a.value < (1 << (8*a.width)):
            raise RouteError('write_value')
        end = a.address + a.width
        if end > LIMIT:
            raise RouteError('address_wrap')
        r = next((r for r in self.regions if r.start <= a.address < r.stop), None)
        if r is None:
            raise RouteError('unmapped')
        if end > r.stop:
            raise RouteError('cross_region')
        widths = r.read_widths if a.operation == 'read' else r.write_widths
        if a.width not in widths:
            raise RouteError('permission_or_width')
        if r.word_aligned and a.width == 2 and a.address & 1:
            raise RouteError('alignment')
        return Route(r.name,r.kind,a.address,a.address-r.start,a.width,a.operation,a.value,
                     tuple(range(a.address,end)),None if a.value is None else a.value.to_bytes(a.width,'big'))
