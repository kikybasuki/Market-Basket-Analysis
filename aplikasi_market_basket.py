import streamlit as st
import pandas as pd
import numpy as np
from mlxtend.frequent_patterns import association_rules, apriori

# Function tampilan
def display_home_page():
    st.title("Analisa data mining untuk market basket analisis dengan algoritma apriori dengan bahasa python")

    st.markdown("---")

    st.header("Muhamad Kiky Basuki")
    st.write("201011401009")

    st.header("Tujuan Aplikasi")
    st.write("Aplikasi ini bertujuan untuk memberikan rekomendasi item yang mungkin diminati oleh pelanggan berdasarkan pola pembelian di keranjang belanja.Serta mengidentifikasi produk yang sering dibeli bersama dan korelasinya. Datatransaksi dianalisis untuk mengetahui hubungan antar barang yang dibeli bersama, dengan tujuan meningkatkanpenempatan produk agar lebih menarik bagi konsumen dan memicu pembelian impulsif")

    st.header("Algoritma Apriori")
    st.write("Algoritma Apriori merupakan algoritma dalam data mining yang digunakan untuk menemukan pola asosiasi dalam data transaksional seperti keranjang belanja. Algoritma ini mencari itemset yang sering muncul bersama dalam transaksi dan menggunakan metrik seperti support, confidence, dan lift untuk menemukan aturan asosiasi yang kuat antara item-item tersebut.")

    st.markdown("---")

def display_application():
   
    df = pd.read_excel("Data Penjualan Moprint.xlsx")

    df['date'] = pd.to_datetime(df['Tanggal'], format="%m-%Y")

    df["month"] = df['date'].dt.month
    df["day"] = df['date'].dt.weekday



    df["month"].replace([i for i in range(1, 12 + 1)], ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], inplace=True)
    df["day"].replace([i for i in range(6 + 1)], ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], inplace=True)

    st.title("Analisis Market Basket")

    def get_data(month = '', day = ''):
        data = df.copy()
        filtered = data.loc[
            (data["month"].str.contains(month.title())) &
            (data["day"].str.contains(day.title()))
        ]
        return filtered if filtered.shape[0] else "Ngga Ada Nih Data Nya!"

    def user_input_features():
        item = st.selectbox("Nama Item", ['Banner', 'Brosur', 'Famplet', 'Id Card', 'Jam Dinding', 'Kalender', 'Kaos Sablon DTF', 'Nota', 'Paperbag', 'Plakat', 'Poster', 'Print DTF UV', 'Roll Banner', 'Sertifikat', 'Spanduk', 'Stampel', 'Stiker Kromo', 'Stiker One Way', 'Stiker UV', 'Stiker Vinil', 'Surat Undangan', 'Tumbler', 'X Banner'])
        month = st.select_slider("month", ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
        day = st.select_slider("day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])

        return month, day, item

    month, day, item = user_input_features()

    data = get_data(month.lower(), day.lower())

    def encode(x):
        if x <=0:
            return 0
        elif x >= 1:
            return 1

    if type(data) != type ("Tidak Ada Rekomendasi Karna Data Tidak Ada 🤷🏽‍♂️"):
        item_count = data.groupby(["Transaksi", "Nama Item"])["Nama Item"].count().reset_index(name="Count")
        item_count_pivot = item_count.pivot_table(index='Transaksi', columns='Nama Item', values='Count', aggfunc='sum').fillna(0)
        item_count_pivot = item_count_pivot.applymap(encode)


        support = 0.01
        frequent_items = apriori(item_count_pivot, min_support= support, use_colnames=True)

        metric = "lift"
        min_threshold = 1

        rules = association_rules(frequent_items, metric=metric, min_threshold=min_threshold)[["antecedents","consequents","support","confidence","lift"]]
        rules.sort_values('confidence', ascending=False,inplace=True)

    def parse_list(x):
        x = list(x)
        if len(x) ==1:
            return x[0]
        elif len(x) > 1:
            return ", ".join(x)


    def return_item_df(item_antecedents):
        data = rules[["antecedents", "consequents"]].copy()

        data["antecedents"] = data["antecedents"].apply(parse_list)
        data["consequents"] = data["consequents"].apply(parse_list)

        filtered_data = data.loc[data["antecedents"] == item_antecedents]

        if not filtered_data.empty:
            return list(filtered_data.iloc[0, :])
        else:
            return None


    def display_recommendations(item, recommendations):
        highlighted_item = f"<span style='background-color: rgb(14, 17, 23); color: #FFFFFF; padding: 5px; border-radius: 5px; font-weight: bold;'>{item}</span>"
        highlighted_rec = f"<span style='background-color: rgb(14, 17, 23); color: #FFFFFF; padding: 5px; border-radius: 5px; font-weight: bold;'>{recommendations[0]}</span>"

        st.markdown(f"""
        <div style='background-color: #000; padding: 10px; border-radius: 5px;'>
            <p>Jika Anda membeli {highlighted_item}, Pelanggan kami juga sering membeli:</p>
            <ol>
                <li>{highlighted_item} dan</li>
                <li>{highlighted_rec}</li>
            </ol>
            <p>Secara Bersamaan.</p>
        </div>
        """, unsafe_allow_html=True)

    if type(data) != type("Tidak Ada Rekomendasi Karna Data Tidak Ada"):
        item_recommendation = return_item_df(item)
        if item_recommendation:
            item, *recommendations = item_recommendation
            display_recommendations(item, recommendations)
        else:
            st.warning("Maaf, tidak ada rekomendasi karena data tidak tersedia")
    else:
        st.warning("Data tidak tersedia, tidak ada rekomendasi")


# Sidebar
selected_page = st.sidebar.radio("Pilih Halaman", ["Home Page", "Aplikasi"])

# tampilan
if selected_page == "Home Page":
    display_home_page()
else:
    display_application()