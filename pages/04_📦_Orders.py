import streamlit as st
from utils.supabase_client import get_supabase
import pandas as pd

supabase = get_supabase()

st.set_page_config(page_title="我的订单", page_icon="📦")

st.markdown("# 📦 我的订单")

if 'user' not in st.session_state:
    st.warning("请先登录以查看订单")
    st.stop()

user_id = st.session_state['user'].id

try:
    # Fetch orders with order items
    orders = supabase.table("orders").select("*, order_items(quantity, unit_price, recipes(title))").eq("user_id", user_id).order("order_time", desc=True).execute()
    
    if not orders.data:
        st.info("您还没有任何订单")
    else:
        for order in orders.data:
            with st.expander(f"订单号: {order['id']} - {order['status']} ({order['order_time'][:10]})"):
                st.write(f"**总金额**: ¥{order.get('total_amount', 0)}")
                st.write(f"**配送地址**: {order.get('delivery_address')}")
                st.write(f"**联系电话**: {order.get('phone_number')}")
                if order.get('notes'):
                    st.write(f"**备注**: {order.get('notes')}")
                
                st.markdown("#### 菜品清单")
                items = order.get('order_items', [])
                if items:
                    df = pd.DataFrame([
                        {
                            "菜品": item['recipes']['title'] if item.get('recipes') else "未知菜品",
                            "数量": item['quantity'],
                            "单价": item['unit_price'],
                            "小计": item['quantity'] * item['unit_price']
                        }
                        for item in items
                    ])
                    st.dataframe(df, hide_index=True)
                else:
                    st.warning("订单详情为空")

except Exception as e:
    st.error(f"加载订单失败: {e}")
