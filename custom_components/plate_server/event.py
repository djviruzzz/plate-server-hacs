from homeassistant.components.event import EventEntity
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.core import callback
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
async def async_setup_entry(hass,entry,add):
    c=hass.data[DOMAIN][entry.entry_id];add([Recognition(c,i) for i in CAMERAS])
