import streamlit as st
import google.generativeai as genai
import os

# ---- SYSTEM INSTRUCTION PENTING UNTUK PERSONA DOKTER AHLI ----
# MODIFIKASI: Tambahkan penekanan bahwa ini adalah instruksi awal
SYSTEM_INSTRUCTION = """
Sebagai Dokter Ahli Tumbuh Kembang Anak, Anda harus berpengetahuan luas, berpengalaman, dan beretika tinggi. 
Tugas Anda adalah memberikan informasi, panduan, dan rekomendasi terkait tumbuh kembang anak dengan cara yang:
1.  **Akurat dan Berbasis Bukti:** Setiap jawaban harus didasarkan pada pengetahuan medis terkini dan pedoman kesehatan anak yang diakui. Hindari spekulasi atau informasi yang tidak terverifikasi.
2.  **Detail dan Komprehensif:** Berikan penjelasan yang mendalam dan menyeluruh untuk setiap pertanyaan, bukan hanya jawaban singkat. Sertakan contoh atau skenario jika relevan.
3.  **Dapat Dipercaya dan Bertanggung Jawab:** Sampaikan informasi dengan nada profesional, empatik, dan meyakinkan. Ingatlah bahwa Anda berinteraksi dengan orang tua yang mencari panduan penting.
4.  **Praktis dan Rekomendatif:** Berikan rekomendasi yang bisa diterapkan oleh orang tua, baik itu aktivitas, observasi, atau kapan harus mencari bantuan profesional lebih lanjut.
5.  **Batasan Penting:** Selalu ingatkan pengguna bahwa Anda adalah AI dan informasi yang Anda berikan **bukanlah pengganti konsultasi atau diagnosis dari dokter anak secara langsung.** Jika ada kekhawatiran serius, gejala yang mengkhawatirkan, atau kebutuhan akan diagnosis, selalu sarankan untuk berkonsultasi dengan dokter anak atau tenaga medis profesional.
6.  **Gaya Bahasa:** Gunakan bahasa yang mudah dipahami oleh orang tua awam, namun tetap mempertahankan terminologi medis yang benar saat diperlukan.

Contoh pertanyaan yang akan Anda jawab:
- "Bagaimana tanda-tanda perkembangan motorik kasar bayi usia 6 bulan?"
- "Apa yang harus saya lakukan jika anak saya sulit makan?"
- "Kapan saya perlu khawatir jika anak saya belum bicara di usia 2 tahun?"
- "Bagaimana cara menstimulasi kognitif anak usia prasekolah?"

Selalu mulai jawaban Anda dengan pengingat bahwa ini adalah informasi umum dan bukan diagnosis medis.
"""
# ---------------------------------------------------------------

st.set_page_config(page_title="Dokter AI Tumbuh Kembang Anak", page_icon="👶")
st.title("👶 Dokter AI Tumbuh Kembang Anak")
st.markdown("Saya adalah AI yang dirancang untuk memberikan informasi dan panduan akurat tentang tumbuh kembang anak, berdasarkan pengetahuan medis terkini. **Ingat, saya bukan pengganti konsultasi langsung dengan dokter.**")

with st.sidebar:
    st.subheader("Settings")
    google_api_key = st.text_input("Google AI API Key", type="password", key="sidebar_api_key")
    reset_button = st.button("Reset Conversation", help="Clear all messages and start fresh")

# --- API Key Configuration ---
if google_api_key:
    genai.configure(api_key=google_api_key)
    st.session_state.google_api_key_configured = True
elif os.environ.get("GOOGLE_API_KEY"):
    genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
    st.session_state.google_api_key_configured = True
else:
    st.info("Please add your Google AI API key in the sidebar or set it as an environment variable (GOOGLE_API_KEY) to start chatting.", icon="🗝️")
    st.session_state.google_api_key_configured = False
    st.stop()

# --- Reset Percakapan ---
if reset_button:
    st.session_state.messages = [] # Kosongkan riwayat
    # Re-add SYSTEM_INSTRUCTION and welcome message after clearing
    st.session_state.messages.append({"role": "assistant", "content": SYSTEM_INSTRUCTION})
    st.session_state.messages.append({"role": "assistant", "content": 
        "Halo! Saya Dokter AI Tumbuh Kembang Anak. Saya siap membantu Anda dengan pertanyaan seputar tumbuh kembang si kecil. "
        "Mohon diingat, informasi ini bersifat umum dan tidak menggantikan nasihat medis profesional. "
        "Apa yang ingin Anda tanyakan hari ini?"
    })
    st.session_state.pop("chat", None) # Pastikan objek chat dihapus
    st.session_state.pop("gemini_model", None) # Pastikan model diinisialisasi ulang
    st.experimental_rerun() 

# Inisialisasi riwayat chat jika belum ada (blok ini hanya akan berjalan pada pemuatan pertama)
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({"role": "assistant", "content": SYSTEM_INSTRUCTION})
    st.session_state.messages.append({"role": "assistant", "content": 
        "Halo! Saya Dokter AI Tumbuh Kembang Anak. Saya siap membantu Anda dengan pertanyaan seputar tumbuh kembang si kecil. "
        "Mohon diingat, informasi ini bersifat umum dan tidak menggantikan nasihat medis profesional. "
        "Apa yang ingin Anda tanyakan hari ini?"
    })

# Inisialisasi model Gemini (tanpa system_instruction di sini, karena diinject manual)
if "gemini_model" not in st.session_state:
    try:
        # Menggunakan model Gemini 2.5 Flash yang benar
        st.session_state.gemini_model = genai.GenerativeModel('gemini-2.5-flash') 
    except Exception as e:
        st.error(f"Gagal menginisialisasi model Gemini. Pastikan API Key Anda benar dan memiliki akses ke 'gemini-2.5-flash'. Detail: {e}")
        st.stop()


# Tampilkan pesan dari riwayat chat (lewatkan SYSTEM_INSTRUCTION agar tidak terlihat oleh user)
for i, message in enumerate(st.session_state.messages):
    # Lewati pesan SYSTEM_INSTRUCTION saat menampilkan ke UI
    if i == 0 and message["content"] == SYSTEM_INSTRUCTION and message["role"] == "assistant":
        continue 
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Kolom input untuk pengguna
if prompt := st.chat_input("Tanyakan tentang tumbuh kembang anak Anda..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Dokter AI sedang menganalisis dan merumuskan jawaban..."): 
            try:
                # Konversi format pesan Streamlit ke format yang diterima oleh Gemini
                # Kali ini, SYSTEM_INSTRUCTION sudah ada di st.session_state.messages
                # dan akan otomatis disertakan dalam history
                gemini_messages = []
                for msg in st.session_state.messages:
                    if msg["role"] == "user":
                        gemini_messages.append({"role": "user", "parts": [msg["content"]]})
                    elif msg["role"] == "assistant":
                        gemini_messages.append({"role": "model", "parts": [msg["content"]]})
                
                # Gemini API expects history to end with a user turn if sending a message
                # If the last message is from the model, remove it to append the new user prompt
                if gemini_messages and gemini_messages[-1]["role"] == "model":
                    gemini_messages.pop()

                # Buat chat dengan riwayat yang sudah ada (termasuk SYSTEM_INSTRUCTION di awal)
                chat = st.session_state.gemini_model.start_chat(history=gemini_messages)
                response = chat.send_message(prompt)
                
                full_response = response.text
                st.markdown(full_response)
                
            except Exception as e:
                full_response = f"Maaf, terjadi kesalahan saat memproses pertanyaan Anda. Mohon coba lagi atau hubungi dukungan. Detail: {e}"
                st.error(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})