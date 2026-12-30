from dataclasses import dataclass
from datetime import date
from django.conf import settings
from django.db import connections
from urllib.parse import urlparse

@dataclass
class ExternalCampaign:
    campaign_id: str
    headline: str
    description: str
    destination_url: str
    call_to_action: str
    image_url: str
    advertiser_name: str
    external: bool = True

def normalize_destination(value):
    value = str(value or "").strip()
    return value if urlparse(value).scheme in {"http", "https"} else f"https://{value}" if value else "#"

def get_dm_sim_campaigns():
    if "dmsim" not in settings.DATABASES:
        return []
    query = """
        SELECT c.id, c.name, c.status, c.startDate, c.endDate,
               c.totalBudget, c.spent, a.headline1, a.description1,
               a.displayUrl, a.cta, a.imageUrl, u.name
        FROM campaigns c
        LEFT JOIN ads a ON a.campaignId = c.id AND a.status = 'Active'
        LEFT JOIN users u ON u.id = c.userId
        WHERE c.status = 'Active'
        ORDER BY c.updatedAt DESC
    """
    try:
        with connections["dmsim"].cursor() as cursor:
            cursor.execute(query)
            columns = [item[0] for item in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    except Exception:
        return []
    today = date.today().isoformat()
    result = []
    for row in rows:
        if row["startDate"] and row["startDate"] > today:
            continue
        if row["endDate"] and row["endDate"] < today:
            continue
        if float(row["spent"] or 0) >= float(row["totalBudget"] or 0):
            continue
        result.append(ExternalCampaign(
            campaign_id=str(row["id"]), headline=row["headline1"] or row["name"],
            description=row["description1"] or "", destination_url=normalize_destination(row["displayUrl"]),
            call_to_action=row["cta"] or "Learn More", image_url=row["imageUrl"] or "",
            advertiser_name=row["name"] or "DM Sim Labs",
        ))
    return result

def record_dm_sim_event(campaign_id, user_id, kind, event_id):
    if "dmsim" not in settings.DATABASES:
        return False
    with connections["dmsim"].cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS socialsim_ad_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaignId TEXT NOT NULL,
                socialUserId TEXT NOT NULL,
                kind TEXT NOT NULL,
                eventId TEXT NOT NULL,
                createdAt TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(campaignId, socialUserId, kind, eventId)
            )
        """)
        cursor.execute("INSERT OR IGNORE INTO socialsim_ad_events (campaignId, socialUserId, kind, eventId) VALUES (?, ?, ?, ?)", [campaign_id, str(user_id), kind, str(event_id)])
        if cursor.rowcount:
            column = "impressions" if kind == "impression" else "clicks" if kind == "click" else None
            if column:
                cursor.execute(f"UPDATE campaigns SET {column} = {column} + 1, updatedAt = CURRENT_TIMESTAMP WHERE id = ?", [campaign_id])
                cursor.execute(f"UPDATE ads SET {column} = {column} + 1 WHERE campaignId = ?", [campaign_id])
    return True
