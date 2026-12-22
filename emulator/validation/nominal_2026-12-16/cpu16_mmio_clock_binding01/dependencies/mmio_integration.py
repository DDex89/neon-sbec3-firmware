"""Opt-in logical data bus adapter; no claim about physical bus beats or CPU fault rollback."""
from mmio_routing import Access, Kind, RouteError, LIMIT

class DataBus:
    def __init__(self, memory, address_map, devices):
        if len(memory) != LIMIT: raise ValueError('backing size')
        if set(devices) != {r.name for r in address_map.regions if r.kind is Kind.MMIO}:
            raise ValueError('device bindings')
        self.memory, self.address_map, self.devices = memory, address_map, dict(devices)
        self.trace = []
    def transfer(self, access):
        r = self.address_map.route(access)  # full validation before dispatch
        if r.operation == 'read':
            v = (self.devices[r.region].read(r.offset,r.width) if r.kind is Kind.MMIO
                 else int.from_bytes(self.memory[r.address:r.address+r.width],'big'))
            if type(v) is not int or not 0 <= v < 1 << (8*r.width):
                raise RouteError('device_read_value')
        else:
            v = r.value
            if r.kind is Kind.MMIO: self.devices[r.region].write(r.offset,r.width,v)
            else: self.memory[r.address:r.address+r.width] = r.write_bytes
        self.trace.append(dict(region=r.region,kind=r.kind.value,operation=r.operation,address=r.address,width=r.width,value=v))
        return v, r.byte_addresses

class RoutedDataMixin:
    """Bind after core construction. Preserve core data address sets for accepted transfers."""
    def bind_data_bus(self,address_map,devices):
        # No implicit remapping of the core's contiguous protected ROM.
        if any(r.start < self.rom_size and r.kind is not Kind.ROM for r in address_map.regions):
            raise ValueError('core ROM conflict')
        self.data_bus = DataBus(self.mem,address_map,devices)
    def _data_transfer(self,address,width,operation,value=None):
        v, addresses = self.data_bus.transfer(Access(address,width,operation,value))
        (self.reads if operation=='read' else self.writes).update(addresses)
        return v
    def rb(self,a): return self._data_transfer(a,1,'read')
    def rw(self,a): return self._data_transfer(a,2,'read')
    def wb(self,a,v): self._data_transfer(a,1,'write',v)
    def ww(self,a,v): self._data_transfer(a,2,'write',v)

class RegisterFixture:
    """Only a synthetic register array with transaction logging, not an ECU device."""
    def __init__(self, initial): self.data=bytearray(initial); self.calls=[]
    def read(self,offset,width):
        v=int.from_bytes(self.data[offset:offset+width],'big'); self.calls.append(('read',offset,width,v)); return v
    def write(self,offset,width,value):
        self.calls.append(('write',offset,width,value)); self.data[offset:offset+width]=value.to_bytes(width,'big')
