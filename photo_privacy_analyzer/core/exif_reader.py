import os

from utils.logger import get_logger

log = get_logger()

try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
except ImportError:
    Image = None
    log.warning("Pillow is not installed; EXIF reading and metadata stripping are disabled.")

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")


def format_exif_value(value):
    if isinstance(value, bytes):
        try:
            return value.decode(errors="replace")
        except Exception:
            return str(value)
    return str(value)


def _to_degrees(value):
    try:
        d = value[0]
        m = value[1]
        s = value[2]

        def _num(v):
            if hasattr(v, "numerator"):
                return v.numerator / v.denominator
            if isinstance(v, tuple):
                return v[0] / v[1]
            return float(v)

        d = _num(d)
        m = _num(m)
        s = _num(s)
        return d + (m / 60.0) + (s / 3600.0)
    except (TypeError, IndexError, ZeroDivisionError, AttributeError) as exc:
        log.debug("Could not convert GPS coordinate to degrees: %s", exc)
        return None


def get_gps_coordinates(tagged):
    gps_info = tagged.get("GPSInfo")
    if not gps_info:
        return None

    gps_data = {}
    for key, value in gps_info.items():
        tag_name = GPSTAGS.get(key, key)
        gps_data[tag_name] = value

    lat = gps_data.get("GPSLatitude")
    lat_ref = gps_data.get("GPSLatitudeRef")
    lon = gps_data.get("GPSLongitude")
    lon_ref = gps_data.get("GPSLongitudeRef")

    if not (lat and lon and lat_ref and lon_ref):
        return None

    latitude = _to_degrees(lat)
    longitude = _to_degrees(lon)
    if latitude is None or longitude is None:
        return None

    if str(lat_ref).upper().startswith("S"):
        latitude = -latitude
    if str(lon_ref).upper().startswith("W"):
        longitude = -longitude

    return round(latitude, 6), round(longitude, 6)


def get_exif_data(file_path):
    data = {
        "camera_model": "—",
        "iso": "—",
        "shutter_speed": "—",
        "aperture": "—",
        "date_taken": "—",
        "software": "—",
        "latitude": "—",
        "longitude": "—",
        "lat_value": None,
        "lon_value": None,
        "has_gps": False,
        "has_exif": False,
    }
    if Image is None:
        return data
    try:
        img = Image.open(file_path)
        raw_exif = img._getexif() if hasattr(img, "_getexif") else None
        if not raw_exif:
            return data
        tagged = {}
        for tag_id, value in raw_exif.items():
            tag_name = TAGS.get(tag_id, tag_id)
            tagged[tag_name] = value

        if not tagged:
            return data

        data["has_exif"] = True

        make = tagged.get("Make")
        model = tagged.get("Model")
        if make and model:
            data["camera_model"] = f"{format_exif_value(make)} {format_exif_value(model)}"
        elif model:
            data["camera_model"] = format_exif_value(model)
        elif make:
            data["camera_model"] = format_exif_value(make)

        if "ISOSpeedRatings" in tagged:
            data["iso"] = f"ISO {format_exif_value(tagged['ISOSpeedRatings'])}"

        if "ExposureTime" in tagged:
            exposure = tagged["ExposureTime"]
            try:
                num = exposure.numerator if hasattr(exposure, "numerator") else exposure[0]
                den = exposure.denominator if hasattr(exposure, "denominator") else exposure[1]
                data["shutter_speed"] = f"{num}/{den} s"
            except Exception:
                data["shutter_speed"] = format_exif_value(exposure)

        if "FNumber" in tagged:
            fnum = tagged["FNumber"]
            try:
                num = fnum.numerator if hasattr(fnum, "numerator") else fnum[0]
                den = fnum.denominator if hasattr(fnum, "denominator") else fnum[1]
                data["aperture"] = f"f/{round(num / den, 1)}"
            except Exception:
                data["aperture"] = format_exif_value(fnum)

        date_taken = (
            tagged.get("DateTimeOriginal")
            or tagged.get("DateTimeDigitized")
            or tagged.get("DateTime")
        )
        if date_taken:
            data["date_taken"] = format_exif_value(date_taken)

        if "Software" in tagged:
            data["software"] = format_exif_value(tagged["Software"])

        coords = get_gps_coordinates(tagged)
        if coords:
            data["latitude"] = f"{coords[0]}"
            data["longitude"] = f"{coords[1]}"
            data["lat_value"] = coords[0]
            data["lon_value"] = coords[1]
            data["has_gps"] = True

        return data
    except FileNotFoundError:
        log.warning("EXIF read failed: file not found: %s", file_path)
        return data
    except Exception as exc:
        log.exception("Unexpected error reading EXIF data from %s: %s", file_path, exc)
        return data
