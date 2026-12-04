import os
from flask import Flask, render_template, request, redirect, url_for, flash
import requests

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "medusa-secret-key")

TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "")
TMDB_BASE_URL = "https://api.themoviedb.org/3"

# Manuel / özel eklemek istediğin çizgi film & animasyon listesi
CUSTOM_ANIMATIONS = [
    {
        "id": "anim-spiderverse-1",
        "title": "Örümcek-Adam: Örümcek Evreninde",
        "original_title": "Spider-Man: Into the Spider-Verse",
        "year": 2018,
        "sub_category": "Aksiyon & Bilim Kurgu",
        "rating": 8.4,
        "poster": "https://image.tmdb.org/t/p/w500/iiZZdoqEYBv6id8su7ImL0oCbD0.jpg",
        "description": "Brooklyn'li genç Miles Morales, çoklu evrenin kapıları açıldığında farklı boyutlardan gelen Örümcek-Adamlarla güçlerini birleştirir.",
        "stream_url": "",
    },
    {
        "id": "anim-spiderverse-2",
        "title": "Örümcek-Adam: Örümcek Evrenine Geçiş",
        "original_title": "Spider-Man: Across the Spider-Verse",
        "year": 2023,
        "sub_category": "Aksiyon & Bilim Kurgu",
        "rating": 8.6,
        "poster": "https://image.tmdb.org/t/p/w500/8Vt6mWEReuy4Of61Lnj5Xj704m8.jpg",
        "description": "Miles Morales, Gwen Stacy ve yeni Örümcek Topluluğu ile karşı karşıya gelerek kendi kaderini çizmeye çalışır.",
        "stream_url": "",
    },
    {
        "id": "anim-walle",
        "title": "WALL-E",
        "original_title": "WALL-E",
        "year": 2008,
        "sub_category": "Aksiyon & Bilim Kurgu",
        "rating": 8.4,
        "poster": "https://image.tmdb.org/t/p/w500/hbhB0yW1ZB38csKpRTpXYGOXMK2.jpg",
        "description": "Terk edilmiş Dünya'da tek başına çöp toplayan küçük robot WALL-E, keşif robotu EVE ile tanıştıktan sonra uzayda büyük bir maceraya atılır.",
        "stream_url": "",
    },
    {
        "id": "anim-incredibles",
        "title": "İnanılmaz Aile",
        "original_title": "The Incredibles",
        "year": 2004,
        "sub_category": "Aksiyon & Bilim Kurgu",
        "rating": 8.0,
        "poster": "https://image.tmdb.org/t/p/w500/2Lqa3hxH9fAu6H8o0Z4nR0z7h6n.jpg",
        "description": "Emekliye ayrılmış süper kahraman bir aile, gizli bir görevle yeniden sahneye dönmek zorunda kalır.",
        "stream_url": "",
    },
    {
        "id": "anim-shrek-2",
        "title": "Shrek 2",
        "original_title": "Shrek 2",
        "year": 2004,
        "sub_category": "Mizah & Fantastik",
        "rating": 7.3,
        "poster": "https://image.tmdb.org/t/p/w500/2yugv2n7H2kU0H8y5h9qN5g0h7M.jpg",
        "description": "Shrek ve Fiona, Uzak Uzak Ülke'deki krallığı ziyaret ederken Çizmeli Kedi ve yeni sürprizlerle karşılaşır.",
        "stream_url": "",
    },
    {
        "id": "anim-kungfu-panda",
        "title": "Kung Fu Panda",
        "original_title": "Kung Fu Panda",
        "year": 2008,
        "sub_category": "Mizah & Fantastik",
        "rating": 7.6,
        "poster": "https://image.tmdb.org/t/p/w500/wWt4JYXTg5k3gGKvja566FfBnz3.jpg",
        "description": "Sakar ve kung fu hayranı panda Po, beklenmedik şekilde Ejderha Savaşçısı seçilir.",
        "stream_url": "",
    },
    {
        "id": "anim-your-name",
        "title": "Senin Adın",
        "original_title": "Kimi no Na wa",
        "year": 2016,
        "sub_category": "Anime",
        "rating": 8.4,
        "poster": "https://image.tmdb.org/t/p/w500/q719jXXEzOoYaps6babgKnONONX.jpg",
        "description": "Birbirini hiç tanımayan iki gencin rüyalarında beden değiştirmesiyle başlayan gizemli ve duygusal bağ.",
        "stream_url": "",
    },
    {
        "id": "anim-spirited-away",
        "title": "Ruhların Kaçışı",
        "original_title": "Sen to Chihiro no Kamikakushi",
        "year": 2001,
        "sub_category": "Anime",
        "rating": 8.6,
        "poster": "https://image.tmdb.org/t/p/w500/39wmItIWsg5sZMyRUHLkWBcuVCM.jpg",
        "description": "Gizemli bir dünyaya giren Chihiro, ailesini kurtarmak için ruhlar hamamında çalışmaya başlar.",
        "stream_url": "",
    },
]


def fetch_tmdb_animations(page=1, sub_category="Tümü"):
    """TMDB üzerinden Animasyon (genre=16) filmlerini çeker."""
    if not TMDB_API_KEY:
        return []

    params = {
        "api_key": TMDB_API_KEY,
        "language": "tr-TR",
        "with_genres": "16",
        "sort_by": "popularity.desc",
        "page": page,
    }

    if sub_category == "Anime":
        params["with_original_language"] = "ja"

    try:
        resp = requests.get(f"{TMDB_BASE_URL}/discover/movie", params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        items = []
        for m in data.get("results", []):
            poster_path = m.get("poster_path")
            items.append({
                "id": f"tmdb-{m.get('id')}",
                "title": m.get("title") or m.get("original_title") or "İsimsiz",
                "original_title": m.get("original_title", ""),
                "year": (m.get("release_date") or "")[:4],
                "sub_category": "Anime" if m.get("original_language") == "ja" else "Genel Animasyon",
                "rating": round(m.get("vote_average", 0), 1),
                "poster": f"https://image.tmdb.org/t/p/w500{poster_path}" if poster_path else "",
                "description": m.get("overview", ""),
                "stream_url": "",
            })
        return items
    except requests.RequestException:
        return []


@app.route("/cizgi-filmler")
def animations_page():
    selected_cat = request.args.get("kategori", "Tümü")
    search_q = request.args.get("q", "").strip().lower()
    page = request.args.get("page", 1, type=int)

    combined = list(CUSTOM_ANIMATIONS)
    tmdb_items = fetch_tmdb_animations(page=page, sub_category=selected_cat)

    existing_titles = {x["title"].lower() for x in combined}
    for t_item in tmdb_items:
        if t_item["title"].lower() not in existing_titles:
            combined.append(t_item)

    if selected_cat and selected_cat != "Tümü":
        combined = [
            item for item in combined
            if item.get("sub_category", "").lower() == selected_cat.lower()
        ]

    if search_q:
        combined = [
            item for item in combined
            if search_q in item.get("title", "").lower()
            or search_q in item.get("original_title", "").lower()
        ]

    categories = [
        "Tümü",
        "Aksiyon & Bilim Kurgu",
        "Mizah & Fantastik",
        "Anime",
        "Genel Animasyon",
    ]

    return render_template(
        "animations.html",
        items=combined,
        categories=categories,
        selected_cat=selected_cat,
        search_q=search_q,
        page=page,
    )


@app.route("/cizgi-filmler/ekle", methods=["POST"])
def add_animation():
    title = request.form.get("title", "").strip()
    year = request.form.get("year", "").strip()
    sub_category = request.form.get("sub_category", "Genel Animasyon").strip()
    poster = request.form.get("poster", "").strip()
    description = request.form.get("description", "").strip()
    stream_url = request.form.get("stream_url", "").strip()

    if not title:
        flash("Film adı boş bırakılamaz.", "error")
        return redirect(url_for("animations_page"))

    CUSTOM_ANIMATIONS.insert(0, {
        "id": f"custom-{len(CUSTOM_ANIMATIONS) + 1}",
        "title": title,
        "original_title": title,
        "year": year,
        "sub_category": sub_category,
        "rating": 0.0,
        "poster": poster,
        "description": description,
        "stream_url": stream_url,
    })
    flash("Çizgi film / animasyon listeye eklendi.", "success")
    return redirect(url_for("animations_page"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
