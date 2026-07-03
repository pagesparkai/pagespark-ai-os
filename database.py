from supabase import create_client
from config import SUPABASE_ENABLED, SUPABASE_URL, SUPABASE_KEY

supabase = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_ENABLED else None

# Example table names used by agents and services
LEADS_TABLE = "leads"
SALES_TABLE = "sales"
AUDITS_TABLE = "audits"
WEBSITES_TABLE = "websites"


class SupabaseUnavailable:
    """Stand-in response returned when Supabase isn't configured.

    Mirrors the .error/.data shape callers already check via getattr().
    """

    error = "Supabase is not configured. Set SUPABASE_URL and SUPABASE_KEY in .env."
    data = []


def get_lead_by_id(lead_id: str):
    if supabase is None:
        return SupabaseUnavailable()
    return supabase.table(LEADS_TABLE).select("*").eq("id", lead_id).single().execute()


def create_lead(payload: dict):
    if supabase is None:
        return SupabaseUnavailable()
    return supabase.table(LEADS_TABLE).insert(payload).execute()


def get_latest_leads(limit: int = 10):
    if supabase is None:
        return SupabaseUnavailable()
    return (
        supabase.table(LEADS_TABLE)
        .select("*")
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )


def update_lead(lead_id: str, payload: dict):
    if supabase is None:
        return SupabaseUnavailable()
    return supabase.table(LEADS_TABLE).update(payload).eq("id", lead_id).execute()


def record_audit(payload: dict):
    if supabase is None:
        return SupabaseUnavailable()
    return supabase.table(AUDITS_TABLE).insert(payload).execute()


def save_website_record(payload: dict):
    if supabase is None:
        return SupabaseUnavailable()
    return supabase.table(WEBSITES_TABLE).insert(payload).execute()
