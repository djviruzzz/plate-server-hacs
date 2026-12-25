"""Pure helpers for the last observed admission assessment."""
def last_admission(data, camera=None):
    if camera is not None:
        lane = data.get('cameras', {}).get(str(camera), {})
        event = lane.get('latest')
        return event if isinstance(event, dict) else None
    latest = [lane.get("latest") for lane in data.get("cameras", {}).values()]
    return max((e for e in latest if isinstance(e, dict)), key=lambda e: e["id"], default=None)

def apply_observation(data, event):
    """Update latest observation immediately, never replay older events."""
    lane_id = str(event["camera"])
    cameras = data["cameras"]
    if lane_id not in cameras:
        return data
    lane = cameras[lane_id]
    prior = lane.get("latest")
    if prior and prior["id"] >= event["id"]:
        return data
    return {**data, "cameras": {**cameras, lane_id: {**lane, "latest": event}}}
