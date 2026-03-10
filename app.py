import streamlit as st
from utils.supabase_client import get_supabase

# Initialize Supabase
supabase = get_supabase()

# Page configuration
st.set_page_config(
    page_title="美食菜谱与点餐系统",
    page_icon="🍳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize Storage (Run once)
@st.cache_resource
def init_storage():
    try:
        supabase_admin = get_supabase(admin=True)
        # Check if bucket exists
        buckets = supabase_admin.storage.list_buckets()
        bucket_names = [b.name for b in buckets]
        if "recipes" not in bucket_names:
            supabase_admin.storage.create_bucket("recipes", options={"public": True})
    except Exception as e:
        # If admin key not available or other error, just log/pass
        print(f"Storage init warning: {e}")

init_storage()

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #f8f9fa;
    }
    .main-header {
        font-family: 'Source Sans Pro', sans-serif;
        color: #FF6B35;
        text-align: center;
    }
    .card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        height: 250px;
        overflow: hidden;
    }
</style>
""", unsafe_allow_html=True)

# Main content
st.markdown("<h1 class='main-header'>欢迎来到美食菜谱与点餐系统 🍳</h1>", unsafe_allow_html=True)

# Hero section
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    ### 发现美食，分享快乐
    在这里，你可以：
    - 浏览精选菜谱，寻找烹饪灵感
    - 记录自己的独家秘方，分享给朋友
    - 在线点餐，享受美食配送到家
    """)
    
    if st.button("开始浏览菜谱", type="primary"):
        st.switch_page("pages/02_📖_Recipes.py")

with col2:
    st.image("https://images.unsplash.com/photo-1546069901-ba9599a7e63c", caption="美味佳肴", use_column_width=True)

# Featured Recipes (Placeholder)
st.markdown("### 🔥 热门推荐")

try:
    response = supabase.table("recipes").select("*").limit(3).execute()
    recipes = response.data
    
    if recipes:
        cols = st.columns(3)
        for idx, recipe in enumerate(recipes):
            with cols[idx]:
                with st.container():
                    if recipe.get('main_image_url'):
                        st.image(recipe['main_image_url'], use_container_width=True)
                    else:
                        st.markdown('<div style="height: 150px; background-color: #f0f0f0; display: flex; align-items: center; justify_content: center;">暂无图片</div>', unsafe_allow_html=True)
                        
                    st.markdown(f"""
                    <div style="padding:10px;">
                        <h4>{recipe.get('title', '无标题')}</h4>
                        <p>{recipe.get('description', '暂无描述')[:50]}...</p>
                        <p>Difficulty: {recipe.get('difficulty', 'Unknown')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"查看详情", key=f"btn_home_{idx}"):
                         st.session_state['selected_recipe_id'] = recipe['id']
                         st.switch_page("pages/99_📝_Recipe_Detail.py")
    else:
        st.info("暂无热门菜谱，快来创建第一个吧！")
        
except Exception as e:
    st.error(f"无法加载推荐菜谱: {e}")

# Sidebar
with st.sidebar:
    if 'user' in st.session_state:
        # Check if user object has email attribute or is a dictionary
        user_email = st.session_state['user'].email if hasattr(st.session_state['user'], 'email') else st.session_state['user'].get('email')
        st.write(f"欢迎, {user_email}")
        if st.button("退出登录"):
            del st.session_state['user']
            if 'user_profile' in st.session_state:
                del st.session_state['user_profile']
            st.rerun()
    else:
        st.write("请先登录以使用完整功能")
        if st.button("去登录"):
            st.switch_page("pages/01_👤_Login.py")
