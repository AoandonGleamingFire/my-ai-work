import streamlit as st
import requests
import urllib.parse
import time

# --- 1. 页面基本配置 ---
st.set_page_config(page_title="ORANGESTAR", page_icon="🖼️", layout="wide")

# --- 2. 注入极简 CSS ---
st.markdown("""
    <style>
    .stApp { background-color: #fcfcfc; color: #1d1d1f; font-family: "PingFang SC", sans-serif; }
    #MainMenu, footer, header {visibility: hidden;}
    [data-testid="stSidebar"] { background-color: #f5f5f7 !important; border-right: 1px solid #e5e5e5; }
    .stButton>button { background-color: #1d1d1f; color: white; border-radius: 25px; border: none; padding: 0.6rem 2.5rem; transition: 0.2s; }
    .stButton>button:hover { background-color: #434345; box-shadow: 0 4px 12px rgba(0,0,0,0.1); color: white; }
    .stChatInputContainer { border-radius: 30px !important; border: 1px solid #d2d2d7 !important; background-color: white !important; }
    .gallery-title { font-size: 48px; font-weight: 700; text-align: center; margin-top: 2rem; color: #1d1d1f; }
    .stImage img { border-radius: 16px; box-shadow: 0 25px 50px -12px rgba(0,0,0,0.15); }
    </style>
    """, unsafe_allow_html=True)

# --- 3. 密钥读取 ---
try:
    API_KEY = st.secrets["pollinations"]["api_key"]
except Exception:
    st.error("🔑 密钥未找到")
    st.stop()

headers = {"Authorization": f"Bearer {API_KEY}"}
BASE_API = "https://gen.pollinations.ai"

# --- 4. 侧边栏：解除限制 ---
with st.sidebar:
    st.markdown("<br><h2 style='text-align: center; font-weight: 700;'>实验室</h2>", unsafe_allow_html=True)
    
    @st.cache_data(ttl=600)
    def fetch_models():
        try:
            res = requests.get(f"{BASE_API}/image/models", headers=headers, timeout=5)
            if res.status_code == 200: return [m['name'] for m in res.json()]
        except: pass
        return ["zimage", "flux", "turbo"]

    models = fetch_models()
    try: idx = models.index("zimage")
    except: idx = 0
    selected_model = st.selectbox("核心引擎", models, index=idx)
    
    with st.expander("📐 画布尺寸 (自由输入)", expanded=True):
        col_w, col_h = st.columns(2)
        width = col_w.number_input("宽度", min_value=64, max_value=8192, value=1024, step=64)
        height = col_h.number_input("高度", min_value=64, max_value=8192, value=1024, step=64)
    
    with st.expander("🧪 进阶调优"):
        guidance = st.slider("引导比例 (CFG)", 1.0, 50.0, 3.5, 0.5)
        quality = st.select_slider("画质等级", ["low", "medium", "high", "hd"], "hd")
        seed = st.number_input("随机种子", -1, step=1)

    with st.expander("🔓 解锁策略"):
        safe = st.toggle("安全过滤", False)
        enhance = st.toggle("AI 提示词增强", False)
        nologo = st.toggle("隐藏水印", True)
        neg_prompt = st.text_input("负向提示词", value="")

# --- 5. 主页面 ---
st.markdown('<div class="gallery-title">ORANGESTAR</div>', unsafe_allow_html=True)


container = st.container()
prompt = st.chat_input("描述你脑海中的画面...")

if prompt:
    with container:
        col1, col2, col3 = st.columns([1, 5, 1])
        with col2:
            st.markdown(f"🖋️ **当前任务:** *{prompt}*")
            encoded_prompt = urllib.parse.quote(prompt)
            params = {
                "model": selected_model, "width": width, "height": height, "seed": seed,
                "nologo": str(nologo).lower(), "enhance": str(enhance).lower(),
                "safe": str(safe).lower(), "guidance_scale": guidance, 
                "quality": quality, "negative_prompt": neg_prompt
            }
            
            with st.status("正在打磨作品...", expanded=True) as status:
                try:
                    res = requests.get(f"{BASE_API}/image/{encoded_prompt}", params=params, headers=headers, timeout=120)
                    if res.status_code == 200:
                        status.update(label="绘制成功", state="complete", expanded=False)
                        st.image(res.content, use_container_width=True)
                        st.download_button("📥 收藏这张图片", res.content, f"art_{int(time.time())}.png", "image/png")
                    else:
                        status.update(label=f"生成受限 (错误码: {res.status_code})", state="error")
                        st.warning("提示：可能是尺寸超过服务器负载或触发了底层安全过滤。")
                except Exception as e:
                    status.update(label="系统超时", state="error")
                    st.error("连接超时：服务器无法在规定时间内完成超大尺寸渲染。")