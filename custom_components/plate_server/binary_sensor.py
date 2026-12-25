from homeassistant.components.binary_sensor import BinarySensorEntity,BinarySensorDeviceClass
from .const import DOMAIN,CAMERAS
from .entity import Base
class Status(Base,BinarySensorEntity):
    def __init__(self,c,camera=None):
        super().__init__(c,'online' if camera else 'recognition','\u0421\u0432\u044f\u0437\u044c' if camera else '\u0420\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u0432\u0430\u043d\u0438\u0435',camera)
        if camera:self._attr_device_class=BinarySensorDeviceClass.CONNECTIVITY
    @property
    def is_on(self):return self.coordinator.data['cameras'][self.camera]['online'] if self.camera else self.coordinator.data['recognition']

async def async_setup_entry(hass,entry,add):
    c=hass.data[DOMAIN][entry.entry_id];add([Status(c),*(Status(c,i) for i in CAMERAS)])
