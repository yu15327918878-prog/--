import streamlit as st
from utils.supabase_client import get_supabase
import pandas as pd

supabase = get_supabase()

st.set_page_config(page_title="浏览菜谱", page_icon="📖", layout="wide")

st.markdown("# 📖 浏览菜谱")

# Search and Filter
with st.expander("🔍 搜索与筛选", expanded=True):
    col1, col2, col3 = st.columns([2, 1, 1])
    search_query = col1.text_input("搜索菜谱名称", placeholder="例如：红烧肉")
    cuisine_filter = col2.selectbox("菜系", ["全部", "中餐", "西餐", "日韩料理", "东南亚菜", "其他"])
    difficulty_filter = col3.selectbox("难度", ["全部", "easy", "medium", "hard"])

# Fetch recipes
try:
    query = supabase.table("recipes").select("*")
    
    if search_query:
        query = query.ilike("title", f"%{search_query}%")
    
    if cuisine_filter != "全部":
        query = query.eq("cuisine_type", cuisine_filter)
        
    if difficulty_filter != "全部":
        query = query.eq("difficulty", difficulty_filter)
        
    response = query.order("created_at", desc=True).execute()
    recipes = response.data
    
    if not recipes:
        st.info("暂无符合条件的菜谱")
    else:
        # Display as grid
        cols = st.columns(3)
        for idx, recipe in enumerate(recipes):
            with cols[idx % 3]:
                with st.container():
                    if recipe.get('main_image_url'):
                        st.image(recipe['main_image_url'], use_container_width=True)
                    else:
                        st.markdown('<div style="height: 150px; background-color: #f0f0f0; display: flex; align-items: center; justify_content: center;">暂无图片</div>', unsafe_allow_html=True)
                    
                    st.markdown(f"""
                    <div style="padding:10px; margin-bottom:10px;">
                        <h4>{recipe.get('title')}</h4>
                        <p style="color:gray;">{recipe.get('cuisine_type', '未知')} · {recipe.get('difficulty', '未知')}</p>
                        <p>{recipe.get('description', '')[:50]}...</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button("查看详情", key=f"btn_view_{recipe['id']}"):
                         st.session_state['selected_recipe_id'] = recipe['id']
                         st.switch_page("pages/99_📝_Recipe_Detail.py")
                         
except Exception as e:
    st.error(f"加载菜谱失败: {e}")
