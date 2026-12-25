from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from .const import DOMAIN,CAMERAS
class Base(CoordinatorEntity):
    _attr_has_entity_name=True
    def __init__(self,c,key,name,camera=None):
        super().__init__(c);self.camera=camera;server=c.entry.unique_id;dev=server if camera is None else server+'_'+camera
        self._attr_unique_id=dev+'_'+key;self._attr_name=name
        self._attr_device_info=DeviceInfo(identifiers={(DOMAIN,dev)},name='Plate Server' if camera is None else CAMERAS[camera],manufacturer='Plate Server',model='Recognition server' if camera is None else 'Camera',**({} if camera is None else {'via_device':(DOMAIN,server)}))
