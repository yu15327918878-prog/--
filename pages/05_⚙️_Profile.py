import streamlit as st
from utils.supabase_client import get_supabase
import time

supabase = get_supabase()

st.set_page_config(page_title="个人中心", page_icon="⚙️")

st.markdown("# ⚙️ 个人中心")

if 'user' not in st.session_state:
    st.warning("请先登录")
    st.stop()

user = st.session_state['user']
user_profile = st.session_state.get('user_profile', {})

# Display User Info
st.markdown("### 👤 基本信息")
col1, col2 = st.columns([1, 3])

with col1:
    if user_profile.get('avatar_url'):
        st.image(user_profile['avatar_url'], width=100)
    else:
        st.info("暂无头像")

with col2:
    st.write(f"**用户名**: {user_profile.get('username', '未设置')}")
    st.write(f"**邮箱**: {user.email}")
    st.write(f"**角色**: {user_profile.get('role', 'user')}")
    created_at = user.created_at
    if hasattr(created_at, 'strftime'):
        created_at_str = created_at.strftime('%Y-%m-%d')
    elif isinstance(created_at, str):
        created_at_str = created_at[:10]
    else:
        created_at_str = str(created_at)[:10]
    st.write(f"**加入时间**: {created_at_str}")

st.markdown("---")

# User's Recipes
st.markdown("### 🍳 我的菜谱")

try:
    my_recipes = supabase.table("recipes").select("*").eq("user_id", user.id).order("created_at", desc=True).execute()
    
    if my_recipes.data:
        for recipe in my_recipes.data:
            with st.expander(f"{recipe['title']} ({recipe['created_at'][:10]})"):
                st.write(recipe['description'])
                col_a, col_b = st.columns(2)
                if col_a.button("编辑", key=f"edit_{recipe['id']}"):
                    st.session_state['edit_recipe_id'] = recipe['id']
                    st.switch_page("pages/06_✏️_Edit_Recipe.py")
                if col_b.button("删除", key=f"del_{recipe['id']}"):
                    try:
                        supabase.table("recipes").delete().eq("id", recipe['id']).execute()
                        st.success("删除成功")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"删除失败: {e}")
    else:
        st.info("您还没有创建任何菜谱")
        if st.button("去创建"):
            st.switch_page("pages/03_✍️_Create.py")

except Exception as e:
    st.error(f"加载菜谱失败: {e}")

# Logout
st.markdown("---")
if st.button("退出登录", type="secondary"):
    try:
        supabase.auth.sign_out()
    except:
        pass
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.success("已退出登录")
    time.sleep(1)
    st.switch_page("app.py")

