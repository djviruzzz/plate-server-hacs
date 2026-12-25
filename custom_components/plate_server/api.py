"""Read-only connection to the configured HTTPS server."""
import asyncio,ipaddress,re,ssl
from pathlib import Path
import aiohttp
from yarl import URL
from homeassistant.helpers.aiohttp_client import async_get_clientsession

def normalize_host(value):
    host=value.strip().strip('[]')
    try:return str(ipaddress.ip_address(host))
    except ValueError:pass
    host=host.rstrip('.').lower()
    if len(host)>253 or not all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',part) for part in host.split('.')):raise ValueError('invalid host')
    return host

def normalize_fingerprint(value):
    pin=value.strip().replace(':','').replace(' ','').lower()
    if pin and not re.fullmatch(r'[a-f0-9]{64}',pin):raise ValueError('invalid SHA-256 fingerprint')
    return pin

class Api:
    def __init__(self,hass,host,port,token,fingerprint,context=None):
        host=normalize_host(host)
        if not 1<=int(port)<=65535 or not re.fullmatch(r'[a-f0-9]{64}',token):raise ValueError('invalid configuration')
        pin=normalize_fingerprint(fingerprint)
        self.session=async_get_clientsession(hass)
        self.base=URL.build(scheme='https',host=host,port=int(port),path='/plate-ha/v1')
        self.headers={'Authorization':'Bearer '+token}
        self.context=aiohttp.Fingerprint(bytes.fromhex(pin)) if pin else (context if context is not None else True)
    @classmethod
    async def create(cls,hass,host,port,token,fingerprint='',legacy=False):
        context=None
        # Local copies from releases before 0.2.0 may still contain their own CA.
        if legacy and not fingerprint:
            path=Path(__file__).with_name('server.crt')
            def trusted_context():return ssl.create_default_context(cafile=str(path)) if path.is_file() else None
            context=await hass.async_add_executor_job(trusted_context)
        return cls(hass,host,port,token,fingerprint,context)
    async def snapshot(self):
        async with asyncio.timeout(8):
            async with self.session.get(self.base/'state',headers=self.headers,ssl=self.context,allow_redirects=False) as r:
                r.raise_for_status();data=await r.json()
        if data.get('version')!=1 or data.get('type')!='snapshot' or not data.get('server_id'):raise ValueError('unexpected API')
        return data
    def connect(self):
        return self.session.ws_connect(self.base/'events',headers=self.headers,ssl=self.context,heartbeat=10,max_msg_size=65536)
