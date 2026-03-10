import os
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@st.cache_resource
def init_supabase(admin: bool = False) -> Client:
    """Initialize Supabase client."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    service_key = os.getenv("SUPABASE_SERVICE_KEY")
    
    if not url:
        st.error("Supabase URL must be set in .env file.")
        st.stop()
        
    if admin and service_key:
        return create_client(url, service_key)
    
    if not key:
        st.error("Supabase Key must be set in .env file.")
        st.stop()
        
    return create_client(url, key)

def get_supabase(admin: bool = False) -> Client:
    """Get Supabase client instance."""
    return init_supabase(admin)
