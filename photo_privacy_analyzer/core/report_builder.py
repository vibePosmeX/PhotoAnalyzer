from utils.i18n import tr


def build_json_payload(file_path, exif_data, score_result):
    exif_data = dict(exif_data or {})
    score_result = dict(score_result or {})
    reasons = [tr(k) for k in score_result.get("reason_keys", [])]
    return {
        "file": file_path,
        "exif": {k: v for k, v in exif_data.items() if k not in ("lat_value", "lon_value")},
        "privacy_score": score_result.get("score", 0),
        "status": score_result.get("status", "SAFE"),
        "risk_factors": reasons,
    }


def build_report_text(file_path, exif_data, score_result):
    exif_data = exif_data or {}
    score_result = score_result or {}
    reasons = [tr(k) for k in score_result.get("reason_keys", [])]

    lines = []
    lines.append(tr("report_heading"))
    lines.append("=" * len(tr("report_heading")))
    lines.append("")
    lines.append(f"{tr('report_file')}: {file_path}")
    lines.append(f"{tr('report_score')}: {score_result.get('score', 0)} / 100")
    status_map = {"SAFE": tr("status_safe"), "MEDIUM": tr("status_medium"), "HIGH": tr("status_high")}
    lines.append(f"{tr('report_status')}: {status_map.get(score_result.get('status', 'SAFE'))}")
    lines.append("")
    lines.append(f"{tr('report_exif')}:")
    if exif_data.get("has_exif"):
        lines.append(f"  {tr('field_model')}: {exif_data.get('camera_model', '—')}")
        lines.append(f"  {tr('field_iso')}: {exif_data.get('iso', '—')}")
        lines.append(f"  {tr('field_shutter')}: {exif_data.get('shutter_speed', '—')}")
        lines.append(f"  {tr('field_aperture')}: {exif_data.get('aperture', '—')}")
        lines.append(f"  {tr('field_date')}: {exif_data.get('date_taken', '—')}")
        lines.append(f"  {tr('field_software')}: {exif_data.get('software', '—')}")
        if exif_data.get("has_gps"):
            lines.append(f"  {tr('field_latitude')}: {exif_data.get('latitude', '—')}")
            lines.append(f"  {tr('field_longitude')}: {exif_data.get('longitude', '—')}")
    else:
        lines.append(f"  {tr('no_exif')}")
    lines.append("")
    lines.append(f"{tr('report_reasons')}:")
    if reasons:
        for r in reasons:
            lines.append(f"  - {r}")
    else:
        lines.append(f"  {tr('report_none')}")
    return "\n".join(lines)
