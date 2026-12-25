from homeassistant.components.binary_sensor import BinarySensorEntity,BinarySensorDeviceClass
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_call_later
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


class AdmissionPulse(Base,BinarySensorEntity):
    """Two-second read-only indicator of the latest live permitted observation."""
    _attr_is_on=False
    def __init__(self,c,camera):
        super().__init__(c,'admission_pulse','\u0418\u043c\u043f\u0443\u043b\u044c\u0441 \u0434\u043e\u043f\u0443\u0441\u043a\u0430',camera)
        self._cancel_reset=None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass,self.coordinator.signal,self.receive))
        self.async_on_remove(self._cancel_timer)

    @callback
    def _cancel_timer(self):
        if self._cancel_reset is not None:
            self._cancel_reset()
            self._cancel_reset=None

    @callback
    def _reset(self, _now=None):
        self._cancel_reset=None
        self._attr_is_on=False
        self.async_write_ha_state()

    @callback
    def receive(self,e):
        if str(e.get('camera'))!=self.camera:
            return
        self._cancel_timer()
        if e.get('permitted') is True and self.coordinator.last_update_success:
            self._attr_is_on=True
            self._cancel_reset=async_call_later(self.hass,2,self._reset)
        else:
            self._attr_is_on=False
        self.async_write_ha_state()

    @callback
    def _handle_coordinator_update(self):
        if not self.coordinator.last_update_success:
            self._cancel_timer()
            self._attr_is_on=False
        super()._handle_coordinator_update()

async def async_setup_entry(hass,entry,add):
    c=hass.data[DOMAIN][entry.entry_id];add([Status(c),AdmissionPermitted(c),*(Status(c,i) for i in CAMERAS),*(AdmissionPermitted(c,i) for i in CAMERAS),*(AdmissionPulse(c,i) for i in CAMERAS)])
