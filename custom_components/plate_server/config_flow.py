"""First-time setup and reconfiguration via the Home Assistant UI."""
import asyncio
import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST,CONF_PORT,CONF_TOKEN
from homeassistant.helpers.selector import TextSelector,TextSelectorConfig,TextSelectorType
from .const import DOMAIN,CONF_FINGERPRINT,DEFAULT_PORT
from .api import Api,normalize_host,normalize_fingerprint
class PlateFlow(config_entries.ConfigFlow,domain=DOMAIN):
    VERSION=1
    async def async_step_user(self,user_input=None):return await self._form('user',user_input)
    async def async_step_reconfigure(self,user_input=None):return await self._form('reconfigure',user_input,self._get_reconfigure_entry())
    async def async_step_reauth(self,entry_data):return await self.async_step_reauth_confirm()
    async def async_step_reauth_confirm(self,user_input=None):return await self._form('reauth_confirm',user_input,self._get_reauth_entry())
    async def _form(self,step,user_input,entry=None):
        errors={};existing=entry.data if entry else {}
        if user_input is not None:
            try:
                host=normalize_host(user_input[CONF_HOST]);port=int(user_input[CONF_PORT]);token=(user_input.get(CONF_TOKEN) or existing.get(CONF_TOKEN,'')).strip();pin=normalize_fingerprint(user_input.get(CONF_FINGERPRINT,''))
                api=await Api.create(self.hass,host,port,token,pin);state=await api.snapshot()
            except aiohttp.ServerFingerprintMismatch:errors['base']='invalid_fingerprint'
            except aiohttp.ClientConnectorCertificateError:errors['base']='invalid_fingerprint'
            except aiohttp.ClientResponseError as e:errors['base']='invalid_auth' if e.status in (401,403) else 'cannot_connect'
            except (aiohttp.ClientError,asyncio.TimeoutError,OSError):errors['base']='cannot_connect'
            except (ValueError,TypeError):errors['base']='invalid_input'
            else:
                data={CONF_HOST:host,CONF_PORT:port,CONF_TOKEN:token,CONF_FINGERPRINT:pin}
                if entry:
                    if entry.unique_id!=state['server_id']:return self.async_abort(reason='wrong_server')
                    return self.async_update_reload_and_abort(entry,data_updates=data)
                await self.async_set_unique_id(state['server_id']);self._abort_if_unique_id_configured()
                return self.async_create_entry(title='Plate Server',data=data)
        defaults={**existing,**(user_input or {})}
        token_field=vol.Optional(CONF_TOKEN) if entry else vol.Required(CONF_TOKEN)
        schema=vol.Schema({vol.Required(CONF_HOST,description={'suggested_value':defaults.get(CONF_HOST,'')}):str,vol.Required(CONF_PORT,default=defaults.get(CONF_PORT,DEFAULT_PORT)):vol.All(vol.Coerce(int),vol.Range(min=1,max=65535)),token_field:TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),vol.Optional(CONF_FINGERPRINT,description={'suggested_value':defaults.get(CONF_FINGERPRINT,'')}):str})
        return self.async_show_form(step_id=step,data_schema=schema,errors=errors)
