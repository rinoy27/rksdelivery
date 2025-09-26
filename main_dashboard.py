# main.py
import streamlit as st
from config import setup_page
# Konfigurasi layout dan halaman dari config
setup_page()

from path import IMAGE_RKS, IMAGE_KMP
from MODUL.login_page import login
from MODUL.main_filter import main_filter
from MODUL.performance_asp import show_performance_asp
from MODUL.performance_kurir import show_performance_kurir
from MODUL.manpower import show_mpp

# Inisialisasi session state
if "login_status" not in st.session_state:
    st.session_state.login_status = False
    st.session_state.username = ""
    st.session_state.level = ""
    st.session_state.filter_applied = False
    st.session_state.filter_mode = None
    st.session_state.filter_periode = None
    st.session_state.filter_tab = None

# Login logic
if not st.session_state.login_status:
    login_status, username, level = login()
    if login_status:
        st.session_state.login_status = True
        st.session_state.username = username
        st.session_state.level = level
        st.session_state.login_success = True
        st.rerun()
else:
    # Sidebar login status dan tombol logout
    st.sidebar.success(f"Login: {st.session_state.username} (Level {st.session_state.level})")

    if st.sidebar.button("Logout"):
        st.session_state.login_status = False
        st.session_state.username = ""
        st.session_state.level = ""
        st.session_state.filter_applied = False
        st.session_state.filter_mode = None
        st.session_state.filter_periode = None
        st.session_state.filter_tab = None
        st.rerun()

        # ---- Utilities Sidebar ----
    with st.sidebar.expander("⚙️ Utilities", expanded=False):
        st.caption("Tools untuk maintenance ringan")

        # 1) Clear cache + paksa data reload
        if st.button("🧹 Clear cache & Refresh data"):
            import time
            try:
                st.cache_data.clear()
            except Exception:
                pass
            try:
                st.cache_resource.clear()
            except Exception:
                pass
            # token untuk memaksa cache miss di fungsi @st.cache_data
            st.session_state["reload_key"] = time.time()
            st.success("Cache dibersihkan. Data akan dimuat ulang.")
            st.rerun()

        # 2) (Opsional) Reset filter session_state
        if st.button("♻️ Reset filter (session_state)"):
            st.session_state.filter_applied = False
            st.session_state.filter_mode = None
            st.session_state.filter_periode = None
            st.session_state.filter_tab = None
            st.success("Filter di-reset.")
            st.rerun()



    # Notifikasi login sukses satu kali
    if st.session_state.get("login_success"):
        st.success("Login berhasil!")
        st.session_state.login_success = False

    # Judul halaman
    col1, col2, col3 = st.columns([1, 6, 1])
    with col1:
        st.image(IMAGE_KMP, width=80)
    with col2:
        st.markdown("<h2 style='text-align: center;'>📦 DASHBOARD DELIVERY 📦</h2>", unsafe_allow_html=True)
    with col3:
        st.image(IMAGE_RKS, width=80)

    # FILTER hanya aktif saat tombol diklik
    main_filter(st.session_state.level)

    if st.session_state.filter_applied and all(k in st.session_state for k in ["filter_mode", "filter_periode", "filter_tab"]):
        filter_result = {
            "mode": st.session_state.filter_mode,
            "periode": st.session_state.filter_periode,
            "tab": st.session_state.filter_tab
        }

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"**Mode:** {filter_result['mode']}")
        with col2:
            st.markdown(f"**Periode:** {filter_result['periode']}")
        with col3:
            st.markdown(f"**Tab Dipilih:** {filter_result['tab']}")

        # >>> Tambahkan satu baris ini: ambil token reload dari session_state
        reload_key = st.session_state.get("reload_key")  # None di run pertama, berubah saat tombol Clear cache ditekan

        # Routing tab
        if filter_result["tab"] == "PERFORMANCE ASP":
            show_performance_asp(
                mode=filter_result["mode"],
                periode=filter_result["periode"],
                reload_key=reload_key,
            )
        elif filter_result["tab"] == "PERFORMANCE KURIR":
            show_performance_kurir(
                mode=filter_result["mode"],
                periode=filter_result["periode"],
                reload_key=reload_key,
            )
        elif filter_result["tab"] == "MANPOWER":
            show_mpp(
                mode=filter_result["mode"],
                periode=filter_result["periode"],
                reload_key=reload_key,
            )

