import streamlit as st
from openai import OpenAI

# Sayfa Ayarları
st.set_page_config(page_title="Rüya Mimarı", page_icon="🌙", layout="centered")

# CSS ile Görsel Düzenleme (Karanlık ve Mistik Tema)
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    .stTextArea textarea {
        background-color: #262730;
        color: #ffffff;
        border-radius: 10px;
    }
    .stButton>button {
        width: 100%;
        background-color: #7c4dff;
        color: white;
        border-radius: 10px;
        height: 50px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #651fff;
        border-color: #651fff;
    }
</style>
""", unsafe_allow_html=True)

# Başlık Bölümü
st.title("🌙 Rüya Mimarı")
st.markdown("*Bilinçaltının fotoğrafını çekmeye hazır mısın?*")

# Kenar Çubuğu (API Anahtarı Girişi - Güvenlik İçin)
with st.sidebar:
    st.header("🔑 Anahtar Girişi")
    api_key = st.text_input("OpenAI API Key", type="password", help="API anahtarını buraya yapıştır.")
    st.info("Bu anahtar sadece senin tarayıcında çalışır, kaydedilmez.")

# Ana Fonksiyonlar
def analyze_dream(dream_text, client):
    """
    Rüyayı GPT-4o ile analiz eder ve DALL-E için prompt oluşturur.
    """
    system_prompt = """
    Sen dünyaca ünlü bir Jungian analist ve sürrealist bir ressamsın.
    Görevin:
    1. Kullanıcının rüyasını analiz et ve ana duyguyu, sembolleri bul.
    2. Bu rüyayı DALL-E 3'ün çizebilmesi için 'İngilizce' görsel bir prompta dönüştür. 
       (Stil: Sinematik, mistik, detaylı, 8k, unreal engine render).
    3. Rüya hakkında 2-3 cümlelik derin, felsefi ve psikolojik bir yorum yap (Türkçe).
    
    Cevabını tam olarak şu formatta ver:
    GÖRSEL_PROMPT: [Buraya İngilizce prompt gelecek]
    YORUM: [Buraya Türkçe yorum gelecek]
    """
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": dream_text}
        ]
    )
    return response.choices[0].message.content

def generate_image(prompt, client):
    """
    DALL-E 3 kullanarak görsel oluşturur.
    """
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    return response.data[0].url

# Kullanıcı Arayüzü Akışı
user_input = st.text_area("Dün gece rüyanda ne gördün?", height=150, placeholder="Örnek: Gökyüzünde uçan dev balıklar gördüm, hava mordu...")

if st.button("Rüyayı Canlandır ✨"):
    if not api_key:
        st.error("Lütfen sol taraftan API anahtarını gir.")
    elif not user_input:
        st.warning("Lütfen önce rüyanı anlat...")
    else:
        try:
            client = OpenAI(api_key=api_key)
            
            with st.spinner('🧠 Bilinçaltın analiz ediliyor (GPT-4o)...'):
                analysis_result = analyze_dream(user_input, client)
                
                # Cevabı parçalayalım
                if "GÖRSEL_PROMPT:" in analysis_result and "YORUM:" in analysis_result:
                    parts = analysis_result.split("YORUM:")
                    image_prompt = parts[0].replace("GÖRSEL_PROMPT:", "").strip()
                    comment = parts[1].strip()
                else:
                    # Format hatası olursa yedek plan
                    image_prompt = analysis_result
                    comment = "Rüyan çok karmaşıktı, görselleştirildi."

            with st.spinner('🎨 Rüyanın fotoğrafı çekiliyor (DALL-E 3)...'):
                image_url = generate_image(image_prompt, client)
            
            # Sonuç Ekranı
            st.success("İşlem Tamamlandı!")
            st.image(image_url, caption="Rüyanın Yansıması")
            
            st.markdown("### 🔮 Psikolojik Yorum")
            st.info(comment)
            
            # Promptu merak edersen görmek için (Debug için)
            with st.expander("Arka planda kullanılan İngilizce Prompt"):
                st.write(image_prompt)
                
        except Exception as e:
            st.error("Bir hata oluştu: " + str(e))