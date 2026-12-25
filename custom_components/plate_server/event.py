from homeassistant.components.event import EventEntity
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later
from .const import DOMAIN,CAMERAS
from .entity import Base
class Recognition(Base,EventEntity):
    _attr_event_types=['recognized']
    def __init__(self,c,camera):super().__init__(c,'recognized','\u0421\u043e\u0431\u044b\u0442\u0438\u0435 \u0440\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u0432\u0430\u043d\u0438\u044f',camera)
    async def async_added_to_hass(self):
        await super().async_added_to_hass();self.async_on_remove(async_dispatcher_connect(self.hass,self.coordinator.signal,self.receive))
    @callback
    def receive(self,e):
        if str(e['camera'])!=self.camera:return
        self._trigger_event('recognized',{'event_id':e['id'],'plate':e['plate'],'permitted':e['permitted'],'camera':self.camera,'observed_at':e['at']});self.async_write_ha_state()

class AdmissionResult(Recognition):
    """Independent read-only admission observation; activity is a transient attribute."""
    _attr_event_types=['permitted','denied']
    def __init__(self,c,camera):
        Base.__init__(self,c,'admission_result','\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u0434\u043e\u043f\u0443\u0441\u043a\u0430',camera)
        self._active=False
        self._cancel_reset=None

    @property
    def extra_state_attributes(self):
        return {'active':self._active}

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self._cancel_timer)

    @callback
    def _cancel_timer(self):
        if self._cancel_reset is not None:
            self._cancel_reset()
            self._cancel_reset=None

    @callback
    def _reset(self, _now=None):
        self._cancel_reset=None
        self._active=False
        self.async_write_ha_state()

    @callback
    def receive(self,e):
        if str(e.get('camera'))!=self.camera or not isinstance(e.get('permitted'),bool):
            return
        self._cancel_timer()
        permitted=e['permitted']
        self._active=permitted and self.coordinator.last_update_success
        if self._active:
            self._cancel_reset=async_call_later(self.hass,2,self._reset)
        self._trigger_event('permitted' if permitted else 'denied',{'event_id':e['id'],'plate':e['plate'],'permitted':permitted,'camera':self.camera,'observed_at':e['at']})
        self.async_write_ha_state()

    @callback
    def _handle_coordinator_update(self):
        if not self.coordinator.last_update_success:
            self._cancel_timer()
            self._active=False
        super()._handle_coordinator_update()

async def async_setup_entry(hass,entry,add):
    c=hass.data[DOMAIN][entry.entry_id];add([*(Recognition(c,i) for i in CAMERAS),*(AdmissionResult(c,i) for i in CAMERAS)])
