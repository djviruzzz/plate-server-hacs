from homeassistant.components.sensor import SensorEntity
from .const import DOMAIN,CAMERAS
from .entity import Base
class PlateSensor(Base,SensorEntity):
    def __init__(self,c,key,name,unit=None,camera=None):
        super().__init__(c,key,name,camera);self.key=key;self._attr_native_unit_of_measurement=unit
    @property
    def native_value(self):
        d=self.coordinator.data
        if self.camera:
            v=d['cameras'][self.camera]
            return v['today'] if self.key=='today' else (v['latest'] or {}).get(self.key)
        m=d['metrics']
        if self.key=='ram_pct':return round(100*m['ram_used']/m['ram_total'],1) if m.get('ram_total') and m.get('ram_used') is not None else None
        if self.key=='disk_free_gb':return round(m['disk_free']/1e9,1) if m.get('disk_free') is not None else None
        return m.get(self.key)
async def async_setup_entry(hass,entry,add):
    c=hass.data[DOMAIN][entry.entry_id]
    entities=[PlateSensor(c,k,n,u) for k,n,u in [('cpu_pct','CPU','%'),('gpu_active_est','GPU (estimated)','%'),('ram_pct','RAM','%'),('disk_pct','Disk','%'),('disk_free_gb','Free disk','GB'),('temp_c','Temperature','\u00b0C'),('uptime_s','Uptime','s')]]
    for i in CAMERAS:
        entities.extend((PlateSensor(c,'plate','\u041f\u043e\u0441\u043b\u0435\u0434\u043d\u0438\u0439 \u043d\u043e\u043c\u0435\u0440',camera=i),PlateSensor(c,'today','\u0420\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u0432\u0430\u043d\u0438\u044f \u0437\u0430 \u0441\u0443\u0442\u043a\u0438',camera=i)))
    add(entities)
