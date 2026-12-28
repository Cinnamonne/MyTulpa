import os
from supabase import create_client, ClientOptions


def get_supabase_client():
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_KEY"]

    return create_client(
        url,
        key,
        options=ClientOptions(auto_refresh_token=False)
    )