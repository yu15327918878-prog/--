import streamlit as st
from utils.supabase_client import get_supabase
import time

supabase = get_supabase()

st.set_page_config(page_title="菜谱详情", page_icon="📝", layout="wide")

if 'selected_recipe_id' not in st.session_state:
    st.warning("请先选择一个菜谱")
    st.stop()

recipe_id = st.session_state['selected_recipe_id']

# Fetch details
try:
    recipe = supabase.table("recipes").select("*").eq("id", recipe_id).single().execute()
    if not recipe.data:
        st.error("菜谱不存在")
        st.stop()
    
    recipe_data = recipe.data
    
    st.title(recipe_data['title'])
    st.markdown(f"**{recipe_data['cuisine_type']}** · {recipe_data['difficulty']} · {recipe_data['prep_time']}分钟准备 · {recipe_data['cook_time']}分钟烹饪")
    
    if recipe_data.get('main_image_url'):
        st.image(recipe_data['main_image_url'], use_column_width=True)
    
    st.markdown("### 📝 简介")
    st.write(recipe_data['description'])
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🥦 食材清单")
        ingredients = supabase.table("recipe_ingredients").select("*").eq("recipe_id", recipe_id).execute()
        if ingredients.data:
            for ing in ingredients.data:
                st.markdown(f"- **{ing['name']}**: {ing['quantity']}")
        else:
            st.info("暂无食材信息")

    with col2:
        st.markdown("### 🍳 制作步骤")
        steps = supabase.table("recipe_steps").select("*").eq("recipe_id", recipe_id).order("step_number").execute()
        if steps.data:
            for step in steps.data:
                st.markdown(f"**步骤 {step['step_number']}**")
                st.write(step['instruction'])
        else:
            st.info("暂无制作步骤")
            
    # Order Section
    st.markdown("---")
    st.markdown("### 🛍️ 下单点菜")
    
    if 'user' in st.session_state:
        with st.form("order_form"):
            quantity = st.number_input("数量", min_value=1, value=1)
            notes = st.text_area("备注", placeholder="少辣、不要葱等")
            address = st.text_input("配送地址", value="默认地址") # Should fetch from user profile
            phone = st.text_input("联系电话", value="13800138000")
            
            submit_order = st.form_submit_button("立即下单")
            
            if submit_order:
                try:
                    # Create Order
                    order_data = {
                        "user_id": st.session_state['user'].id,
                        "status": "pending",
                        "total_amount": 0, # Calculate price if recipes have price. Assuming free/demo for now or add price field.
                        "delivery_address": address,
                        "phone_number": phone,
                        "notes": notes
                    }
                    
                    # For MVP, we need price in recipe. Let's assume a default price or fetch if exists.
                    # Recipe table doesn't have price in my SQL? 
                    # Checking SQL... recipes table does NOT have price.
                    # I should add price to recipe or order_items.
                    # Let's assume a fixed price for demo or add it to table.
                    # For now, let's just use 0 or a random price.
                    price = 25.0 # Mock price
                    
                    order_res = supabase.table("orders").insert(order_data).execute()
                    order_id = order_res.data[0]['id']
                    
                    # Create Order Item
                    item_data = {
                        "order_id": order_id,
                        "recipe_id": recipe_id,
                        "quantity": quantity,
                        "unit_price": price
                    }
                    supabase.table("order_items").insert(item_data).execute()
                    
                    st.success("下单成功！")
                    time.sleep(1)
                    st.switch_page("pages/04_📦_Orders.py")
                    
                except Exception as e:
                    st.error(f"下单失败: {e}")
    else:
        st.info("请先登录后下单")
        if st.button("去登录"):
            st.switch_page("pages/01_👤_Login.py")

except Exception as e:
    st.error(f"加载详情失败: {e}")

