"""Constants for TikTok Explore categories and User Feed sort modes."""

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

# Official TikTok Explore categories from `webapp.explore.categoryList`
# plus the UI "Trending" tab (type 125).
EXPLORE_CATEGORIES = [
    {
        "id": 120,
        "name": "All",
        "slug": "all",
        "aliases": ["all", "tất cả", "tat ca", "tat_ca", "general"],
    },
    {
        "id": 125,
        "name": "Trending",
        "slug": "trending",
        "aliases": ["trending", "xu hướng", "xu huong", "thịnh hành", "thinh hanh"],
    },
    {
        "id": 101,
        "name": "Shows",
        "slug": "shows",
        "aliases": ["shows", "show", "chương trình", "chuong trinh", "tv"],
    },
    {
        "id": 104,
        "name": "Comedy",
        "slug": "comedy",
        "aliases": ["comedy", "hài kịch", "hai kich", "hài", "hai", "funny"],
    },
    {
        "id": 100,
        "name": "Anime & Comics",
        "slug": "anime_comics",
        "aliases": [
            "anime & comics",
            "anime_comics",
            "anime",
            "comics",
            "hoạt hình",
            "hoat hinh",
            "anime & hoạt hình",
        ],
    },
    {
        "id": 103,
        "name": "Games",
        "slug": "games",
        "aliases": ["games", "game", "gaming", "trò chơi", "tro choi"],
    },
    {
        "id": 105,
        "name": "Daily Life",
        "slug": "daily_life",
        "aliases": ["daily life", "daily_life", "daily", "đời sống", "doi song", "cuộc sống", "cuoc song"],
    },
    {
        "id": 112,
        "name": "Sports",
        "slug": "sports",
        "aliases": ["sports", "sport", "thể thao", "the thao"],
    },
    {
        "id": 116,
        "name": "Education",
        "slug": "education",
        "aliases": ["education", "edu", "giáo dục", "giao duc", "học tập", "hoc tap"],
    },
    {
        "id": 111,
        "name": "Food",
        "slug": "food",
        "aliases": ["food", "ẩm thực", "am thuc", "đồ ăn", "do an", "nấu ăn", "nau an"],
    },
    {
        "id": 114,
        "name": "Society",
        "slug": "society",
        "aliases": ["society", "xã hội", "xa hoi", "tin tức", "tin tuc"],
    },
    {
        "id": 107,
        "name": "Relationship",
        "slug": "relationship",
        "aliases": ["relationship", "tình cảm", "tinh cam", "mối quan hệ", "moi quan he"],
    },
    {
        "id": 102,
        "name": "Beauty Care",
        "slug": "beauty_care",
        "aliases": ["beauty care", "beauty_care", "beauty", "làm đẹp", "lam dep", "chăm sóc sắc đẹp"],
    },
    {
        "id": 113,
        "name": "Animals",
        "slug": "animals",
        "aliases": ["animals", "animal", "pets", "động vật", "dong vat", "thú cưng", "thu cung"],
    },
    {
        "id": 115,
        "name": "Cars",
        "slug": "cars",
        "aliases": ["cars", "car", "auto", "xe hơi", "xe hoi", "ô tô", "o to"],
    },
    {
        "id": 106,
        "name": "Family",
        "slug": "family",
        "aliases": ["family", "gia đình", "gia dinh"],
    },
    {
        "id": 109,
        "name": "Outfit",
        "slug": "outfit",
        "aliases": ["outfit", "fashion", "thời trang", "thoi trang", "trang phục", "trang phuc"],
    },
    {
        "id": 118,
        "name": "Technology",
        "slug": "technology",
        "aliases": ["technology", "tech", "công nghệ", "cong nghe"],
    },
    {
        "id": 108,
        "name": "Drama",
        "slug": "drama",
        "aliases": ["drama", "phim", "kịch", "kich"],
    },
    {
        "id": 117,
        "name": "Fitness & Health",
        "slug": "fitness_health",
        "aliases": [
            "fitness & health",
            "fitness_health",
            "fitness",
            "health",
            "sức khỏe",
            "suc khoe",
            "thể hình",
            "the hinh",
        ],
    },
    {
        "id": 119,
        "name": "Singing & Dancing",
        "slug": "singing_dancing",
        "aliases": [
            "singing & dancing",
            "singing_dancing",
            "music",
            "dance",
            "ca hát & nhảy múa",
            "ca hat",
            "nhảy",
            "nhay",
            "âm nhạc",
            "am nhac",
        ],
    },
    {
        "id": 110,
        "name": "Lipsync",
        "slug": "lipsync",
        "aliases": ["lipsync", "lip sync", "hát nhép", "hat nhep"],
    },
]

# User profile feed sorting options (`post_item_list_request_type` query param)
USER_FEED_SORT_MODES = {
    "latest": {
        "request_type": "0",
        "index": 0,
        "labels": ["Latest", "Mới nhất"],
        "aliases": ["latest", "newest", "new", "recent", "mới nhất", "moi nhat", "moi_nhat", "0"],
    },
    "popular": {
        "request_type": "1",
        "index": 1,
        "labels": ["Popular", "Phổ biến", "Phổ biến nhất"],
        "aliases": ["popular", "most_popular", "top", "phổ biến", "phổ biến nhất", "pho bien", "pho bien nhat", "pho_bien", "1"],
    },
    "oldest": {
        "request_type": "2",
        "index": 2,
        "labels": ["Oldest", "Cũ nhất"],
        "aliases": ["oldest", "old", "earliest", "cũ nhất", "cu nhat", "cu_nhat", "2"],
    },
}
