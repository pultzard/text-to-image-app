import streamlit as st
import requests
from PIL import Image
import io

# 读取 API Key（从 Streamlit secrets 中获取）
API_KEY = st.secrets["SILICONFLOW_API_KEY"]
API_URL = "https://api.siliconflow.cn/v1/images/generations"
MODEL = "Kwai-Kolors/Kolors"   # 或你喜欢的模型

st.set_page_config(page_title="AI 文生图工具", layout="centered")
st.title("🎨 AI 文生图（硅基流动）")
st.caption("输入描述，帮你生成图片")

# 输入区域
prompt = st.text_area(
    "正向提示词（描述画面）",
    value="一只可爱的橘猫坐在樱花树下，二次元风格，高清，细节丰富",
    height=100
)

negative_prompt = st.text_area(
    "反向提示词（不想出现的内容）",
    value="模糊，低分辨率，丑陋，变形，水印",
    height=80
)

# 参数区域
col1, col2 = st.columns(2)
with col1:
    size = st.selectbox("尺寸", ["512x512", "768x768", "1024x1024", "1024x768", "1280x720"], index=2)
with col2:
    steps = st.number_input("步数", min_value=1, max_value=50, value=20, step=1)

# 生成按钮
if st.button("✨ 开始生成", use_container_width=True):
    if not prompt.strip():
        st.warning("请输入正向提示词")
    else:
        with st.spinner("正在生成中，请稍等..."):
            try:
                headers = {
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": MODEL,
                    "prompt": prompt,
                    "negative_prompt": negative_prompt,
                    "size": size,
                    "num_inference_steps": steps,
                    "n": 1
                }
                response = requests.post(API_URL, json=payload, headers=headers, timeout=60)
                if response.status_code != 200:
                    st.error(f"API 错误：{response.status_code}\n{response.text}")
                else:
                    data = response.json()
                    img_url = data["data"][0]["url"]
                    img_resp = requests.get(img_url, timeout=30)
                    img = Image.open(io.BytesIO(img_resp.content))
                    st.image(img, caption="生成的图片", use_container_width=True)
                    
                    # 保存按钮
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    st.download_button(
                        label="📥 下载图片",
                        data=buf.getvalue(),
                        file_name="generated_image.png",
                        mime="image/png",
                        use_container_width=True
                    )
            except requests.exceptions.Timeout:
                st.error("请求超时，请检查网络连接后重试")
            except Exception as e:
                st.error(f"异常：{str(e)}")

st.markdown("---")
st.caption("基于硅基流动 API | Kwai-Kolors 模型 | 你的专属 AI 画师")