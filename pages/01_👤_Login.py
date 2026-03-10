import streamlit as st
import time
from utils.supabase_client import get_supabase

supabase = get_supabase()

st.set_page_config(page_title="登录/注册", page_icon="👤")

st.markdown("# 👤 用户登录/注册")

tab1, tab2 = st.tabs(["登录", "注册"])

with tab1:
    st.header("登录")
    email = st.text_input("邮箱", key="login_email")
    password = st.text_input("密码", type="password", key="login_password")
    
    if st.button("登录", type="primary"):
        try:
            with st.spinner("登录中..."):
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })
                st.session_state['user'] = response.user
                st.session_state['access_token'] = response.session.access_token
                
                # Fetch user profile from public.users
                try:
                    user_data = supabase.table("users").select("*").eq("id", response.user.id).single().execute()
                    if user_data.data:
                        st.session_state['user_profile'] = user_data.data
                except Exception as e:
                    # If user doesn't exist in public.users (legacy/error), maybe create or ignore
                    pass
                    
                st.success("登录成功！")
                time.sleep(1)
                st.switch_page("app.py")
        except Exception as e:
            st.error(f"登录失败: {e}")

with tab2:
    st.header("注册")
    reg_email = st.text_input("邮箱", key="reg_email")
    reg_password = st.text_input("密码", type="password", key="reg_password", help="至少6位字符")
    reg_username = st.text_input("用户名", key="reg_username")
    
    if st.button("注册"):
        if len(reg_password) < 6:
            st.error("密码长度至少需要6位")
        else:
            try:
                with st.spinner("注册中..."):
                    # 1. Register in Auth
                    response = supabase.auth.sign_up({
                        "email": reg_email,
                        "password": reg_password,
                        "options": {
                            "data": {
                                "username": reg_username
                            }
                        }
                    })
                    
                    if response.user:
                        # 2. Create entry in public.users
                        # Note: In a production app, use a Database Trigger for this.
                        user_data = {
                            "id": response.user.id,
                            "email": reg_email,
                            "username": reg_username,
                            "password_hash": "managed_by_supabase_auth", # Placeholder
                            "role": "user"
                        }
                        supabase.table("users").insert(user_data).execute()
                        
                        st.success("注册成功！请检查邮箱进行验证，或者直接登录（如果已禁用邮箱验证）。")
            except Exception as e:
                st.error(f"注册失败: {e}")

