from homeassistant.components.binary_sensor import BinarySensorEntity,BinarySensorDeviceClass
from .const import DOMAIN,CAMERAS
from .entity import Base
from .admission import last_admission
class Status(Base,BinarySensorEntity):
    def __init__(self,c,camera=None):
        super().__init__(c,'online' if camera else 'recognition','\u0421\u0432\u044f\u0437\u044c' if camera else '\u0420\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u0432\u0430\u043d\u0438\u0435',camera)
        if camera:self._attr_device_class=BinarySensorDeviceClass.CONNECTIVITY
    @property
    def is_on(self):return self.coordinator.data['cameras'][self.camera]['online'] if self.camera else self.coordinator.data['recognition']

class AdmissionPermitted(Base,BinarySensorEntity):
    """Last observed registry assessment, not an access command."""
    def __init__(self,c,camera=None):
        super().__init__(c,'last_admission_permitted','\u0414\u043e\u043f\u0443\u0441\u043a \u0440\u0430\u0437\u0440\u0435\u0448\u0451\u043d',camera)
    @property
    def is_on(self):
        e=last_admission(self.coordinator.data,self.camera)
        return e['permitted'] if e is not None and isinstance(e.get('permitted'),bool) else None
    @property
    def extra_state_attributes(self):
        e=last_admission(self.coordinator.data,self.camera)
        return {'event_id':e['id'],'camera':e['camera'],'observed_at':e['at']} if e else {}

async def async_setup_entry(hass,entry,add):
    c=hass.data[DOMAIN][entry.entry_id];add([Status(c),AdmissionPermitted(c),*(Status(c,i) for i in CAMERAS),*(AdmissionPermitted(c,i) for i in CAMERAS)])
