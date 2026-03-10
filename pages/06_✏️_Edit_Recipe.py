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

st.set_page_config(page_title="编辑菜谱", page_icon="✏️")

st.markdown("# ✏️ 编辑菜谱")

if 'user' not in st.session_state:
    st.warning("请先登录")
    st.stop()

if 'edit_recipe_id' not in st.session_state:
    st.warning("请先选择要编辑的菜谱")
    if st.button("返回个人中心"):
        st.switch_page("pages/05_⚙️_Profile.py")
    st.stop()

recipe_id = st.session_state['edit_recipe_id']

# Fetch existing data
try:
    recipe_res = supabase.table("recipes").select("*").eq("id", recipe_id).single().execute()
    recipe = recipe_res.data
    
    steps_res = supabase.table("recipe_steps").select("*").eq("recipe_id", recipe_id).order("step_number").execute()
    steps_list = steps_res.data
    
    ing_res = supabase.table("recipe_ingredients").select("*").eq("recipe_id", recipe_id).execute()
    ing_list = ing_res.data
    
except Exception as e:
    st.error(f"加载数据失败: {e}")
    st.stop()

# Pre-fill form
with st.form("edit_recipe_form"):
    title = st.text_input("菜谱名称", value=recipe['title'])
    description = st.text_area("简介", value=recipe.get('description', ''))
    
    col1, col2 = st.columns(2)
    with col1:
        cuisine_options = ["中餐", "西餐", "日韩料理", "东南亚菜", "其他"]
        curr_cuisine = recipe.get('cuisine_type')
        cuisine_index = cuisine_options.index(curr_cuisine) if curr_cuisine in cuisine_options else 0
        cuisine_type = st.selectbox("菜系", cuisine_options, index=cuisine_index)
        
        difficulty_options = ["easy", "medium", "hard"]
        curr_diff = recipe.get('difficulty')
        diff_index = difficulty_options.index(curr_diff) if curr_diff in difficulty_options else 1
        difficulty = st.select_slider("难度", options=difficulty_options, value=curr_diff)
        
    with col2:
        prep_time = st.number_input("准备时间 (分钟)", min_value=0, value=recipe.get('prep_time', 0))
        cook_time = st.number_input("烹饪时间 (分钟)", min_value=0, value=recipe.get('cook_time', 0))
        servings = st.number_input("份量 (人)", min_value=1, value=recipe.get('servings', 1))

    st.markdown("### 📸 图片更新")
    if recipe.get('main_image_url'):
        st.image(recipe['main_image_url'], width=200, caption="当前图片")
    uploaded_file = st.file_uploader("更换主图 (留空则保持原图)", type=["jpg", "png", "jpeg", "heic", "heif"])
    
    st.markdown("### 📝 制作步骤")
    steps_text_val = "\n".join([s['instruction'] for s in steps_list])
    steps_text = st.text_area("制作步骤 (每行一步)", height=150, value=steps_text_val)
    
    st.markdown("### 🥦 食材清单")
    ing_text_val = "\n".join([f"{ing['name']} {ing['quantity']}" for ing in ing_list])
    ingredients_text = st.text_area("食材清单 (每行一个，格式：名称 数量)", height=100, value=ing_text_val)

    col_sub, col_cancel = st.columns([1, 1])
    submitted = col_sub.form_submit_button("保存修改", type="primary")
    # Form submit button reloads page, so cancel button inside form works as submit too if not careful.
    # Usually cancel is outside form or handled differently. Let's keep it simple.
    
    if submitted:
        if not title:
            st.error("请输入菜谱名称")
        else:
            try:
                # 1. Upload Image if new file
                image_url = recipe.get('main_image_url')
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
                        project_url = os.getenv("SUPABASE_URL")
                        image_url = f"{project_url}/storage/v1/object/public/{bucket_name}/{file_name}"
                    except Exception as upload_error:
                        st.error(f"图片上传失败: {upload_error}")
                        import traceback
                        st.code(traceback.format_exc())
                        st.stop()
                
                # 2. Update Recipe
                recipe_data = {
                    "title": title,
                    "description": description,
                    "cuisine_type": cuisine_type,
                    "difficulty": difficulty,
                    "prep_time": prep_time,
                    "cook_time": cook_time,
                    "servings": servings,
                    "main_image_url": image_url,
                    "updated_at": "now()"
                }
                
                supabase.table("recipes").update(recipe_data).eq("id", recipe_id).execute()
                
                # 3. Update Steps (Delete all and re-insert for simplicity in MVP)
                # First delete existing steps
                supabase.table("recipe_steps").delete().eq("recipe_id", recipe_id).execute()
                
                steps = [s.strip() for s in steps_text.split('\n') if s.strip()]
                if steps:
                    steps_data = [{"recipe_id": recipe_id, "step_number": i+1, "instruction": s} for i, s in enumerate(steps)]
                    supabase.table("recipe_steps").insert(steps_data).execute()
                
                # 4. Update Ingredients
                # First delete existing ingredients
                supabase.table("recipe_ingredients").delete().eq("recipe_id", recipe_id).execute()
                
                ingredients = [i.strip() for i in ingredients_text.split('\n') if i.strip()]
                if ingredients:
                    ing_data = []
                    for ing in ingredients:
                        parts = ing.split(' ', 1)
                        name = parts[0]
                        quantity = parts[1] if len(parts) > 1 else ""
                        ing_data.append({"recipe_id": recipe_id, "name": name, "quantity": quantity})
                    supabase.table("recipe_ingredients").insert(ing_data).execute()
                
                st.success("修改保存成功！")
                time.sleep(1)
                del st.session_state['edit_recipe_id']
                st.switch_page("pages/05_⚙️_Profile.py")
                
            except Exception as e:
                st.error(f"保存失败: {e}")

if st.button("取消"):
    del st.session_state['edit_recipe_id']
    st.switch_page("pages/05_⚙️_Profile.py")
