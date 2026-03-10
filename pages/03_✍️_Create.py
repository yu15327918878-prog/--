import streamlit as st
import time
from utils.supabase_client import get_supabase
import uuid
import os
import io
from PIL import Image
from pillow_heif import register_heif_opener

# Register HEIF opener
register_heif_opener()

supabase = get_supabase()

st.set_page_config(page_title="创建菜谱", page_icon="✍️")

st.markdown("# ✍️ 创建新菜谱")

if 'user' not in st.session_state:
    st.warning("请先登录以创建菜谱")
    st.stop()

with st.form("create_recipe_form"):
    title = st.text_input("菜谱名称", placeholder="例如：红烧肉")
    description = st.text_area("简介", placeholder="这道菜背后的故事...")
    
    col1, col2 = st.columns(2)
    with col1:
        cuisine_type = st.selectbox("菜系", ["中餐", "西餐", "日韩料理", "东南亚菜", "其他"])
        difficulty = st.select_slider("难度", options=["easy", "medium", "hard"], value="medium")
    with col2:
        prep_time = st.number_input("准备时间 (分钟)", min_value=0, value=15)
        cook_time = st.number_input("烹饪时间 (分钟)", min_value=0, value=30)
        servings = st.number_input("份量 (人)", min_value=1, value=2)

    st.markdown("### 📸 图片上传")
    uploaded_file = st.file_uploader("上传主图", type=["jpg", "png", "jpeg", "heic", "heif"])
    
    st.markdown("### 📝 制作步骤")
    # For MVP, just a text area for steps, or dynamic inputs if possible. 
    # Streamlit forms don't support dynamic addition well without reruns.
    # We'll use a text area where each line is a step for simplicity in MVP.
    steps_text = st.text_area("制作步骤 (每行一步)", height=150, placeholder="1. 洗净五花肉\n2. 切块焯水\n3. ...")
    
    st.markdown("### 🥦 食材清单")
    ingredients_text = st.text_area("食材清单 (每行一个，格式：名称 数量)", height=100, placeholder="五花肉 500g\n生姜 3片\n...")

    submitted = st.form_submit_button("发布菜谱")
    
    if submitted:
        if not title:
            st.error("请输入菜谱名称")
        else:
            try:
                user_id = st.session_state['user'].id
                
                # 1. Upload Image if exists
                image_url = None
                if uploaded_file:
                    file_ext = uploaded_file.name.split(".")[-1].lower()
                    
                    # Convert HEIC to JPEG if needed
                    if file_ext in ['heic', 'heif']:
                        try:
                            image = Image.open(uploaded_file)
                            # Convert to RGB if necessary (HEIC might be RGBA or other)
                            if image.mode != 'RGB':
                                image = image.convert('RGB')
                            
                            # Save to byte buffer as JPEG
                            img_byte_arr = io.BytesIO()
                            image.save(img_byte_arr, format='JPEG', quality=85)
                            file_bytes = img_byte_arr.getvalue()
                            
                            # Update extension and content type
                            file_ext = 'jpg'
                            content_type = 'image/jpeg'
                        except Exception as convert_error:
                            st.error(f"HEIC图片转换失败: {convert_error}")
                            st.stop()
                    else:
                        file_bytes = uploaded_file.getvalue()
                        content_type = uploaded_file.type

                    file_name = f"{uuid.uuid4()}.{file_ext}"
                    try:
                        # Try to upload to 'recipes' bucket
                        bucket_name = "recipes"
                        
                        # Use admin client if available to bypass RLS issues for demo
                        try:
                            supabase_admin = get_supabase(admin=True)
                            supabase_client = supabase_admin
                        except:
                            supabase_client = supabase

                        supabase_client.storage.from_(bucket_name).upload(
                            file_name,
                            file_bytes,
                            {"content-type": content_type}
                        )
                        # Construct public URL
                        project_url = os.getenv("SUPABASE_URL")
                        image_url = f"{project_url}/storage/v1/object/public/{bucket_name}/{file_name}"
                        
                    except Exception as upload_error:
                        st.error(f"图片上传失败: {upload_error}")
                        # If upload fails, we stop the process so user knows image wasn't saved.
                        # Or we can continue but warn.
                        # Let's print detailed error to help debug.
                        import traceback
                        st.code(traceback.format_exc())
                        st.stop()
                
                # 2. Insert Recipe
                recipe_data = {
                    "user_id": user_id,
                    "title": title,
                    "description": description,
                    "cuisine_type": cuisine_type,
                    "difficulty": difficulty,
                    "prep_time": prep_time,
                    "cook_time": cook_time,
                    "servings": servings,
                    "main_image_url": image_url
                }
                
                response = supabase.table("recipes").insert(recipe_data).execute()
                recipe_id = response.data[0]['id']
                
                # 3. Insert Steps
                steps = [s.strip() for s in steps_text.split('\n') if s.strip()]
                if steps:
                    steps_data = [{"recipe_id": recipe_id, "step_number": i+1, "instruction": s} for i, s in enumerate(steps)]
                    supabase.table("recipe_steps").insert(steps_data).execute()
                
                # 4. Insert Ingredients
                ingredients = [i.strip() for i in ingredients_text.split('\n') if i.strip()]
                if ingredients:
                    ing_data = []
                    for ing in ingredients:
                        parts = ing.split(' ', 1)
                        name = parts[0]
                        quantity = parts[1] if len(parts) > 1 else ""
                        ing_data.append({"recipe_id": recipe_id, "name": name, "quantity": quantity})
                    supabase.table("recipe_ingredients").insert(ing_data).execute()
                
                st.success("菜谱发布成功！")
                time.sleep(1)
                st.switch_page("pages/02_📖_Recipes.py")
                
            except Exception as e:
                st.error(f"发布失败: {e}")
