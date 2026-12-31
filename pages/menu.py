# ==========================================
# 1. 필요한 라이브러리 불러오기
# ==========================================

import random
from base64 import b64encode
from io import BytesIO
from pathlib import Path
from unicodedata import normalize
from urllib.parse import quote

import streamlit as st
from PIL import Image, ImageOps


# ==========================================
# 2. 웹페이지 기본 설정
# ==========================================

st.set_page_config(
    page_title="오늘 뭐 먹지? · 국밥집",
    page_icon="🍲"
)


# ==========================================
# 3. 국밥 메뉴 목록 설정
# ==========================================

menus = {
    "고깃국": [
        "돼지국밥",
        "순대국밥",
        "소머리국밥",
        "선지국밥"
    ],

    "채소국": [
        "콩나물국밥",
        "우거지국밥"
    ],

    "해물국": [
        "굴국밥",
        "황태국밥"
    ]
}


# ==========================================
# 4. 이미지 폴더에서 국밥 사진 불러오기
# ==========================================

# menu.py가 있는 위치에서 images 폴더를 찾습니다.
folder = Path(__file__).resolve().parent / "images"

# 사진 정보를 저장할 딕셔너리
photos = {}

# 이미지 폴더가 존재하는지 확인합니다.
if folder.is_dir():

    for path in sorted(folder.iterdir()):

        # 지원하는 이미지 파일 형식을 확인합니다.
        if path.is_file() and path.suffix.lower() in {
            ".jpg", ".jpeg", ".png", ".webp"
        }:

            # 한글 파일 이름을 정규화하여 저장합니다.
            photos[normalize("NFC", path.stem)] = path


# ==========================================
# 5. 이미지 크기 조절 및 캐시 저장
# ==========================================

# 이미 처리한 사진은 재사용하여 로딩 속도를 높입니다.
@st.cache_data(max_entries=32, show_spinner=False)
def photo_url(path, modified, width):

    with Image.open(path) as source:

        # 스마트폰으로 찍은 사진의 방향을 보정합니다.
        image = ImageOps.exif_transpose(source)

        # 이미지 비율을 유지하면서 크기를 줄입니다.
        image.thumbnail((width, width))

        # 사진을 메모리에 저장합니다.
        output = BytesIO()

        image.convert("RGB").save(
            output,
            "JPEG",
            quality=88
        )

        # HTML에서 사용할 수 있는 이미지 주소로 변환합니다.
        return (
            "data:image/jpeg;base64,"
            + b64encode(output.getvalue()).decode()
        )


# ==========================================
# 6. 기본 국밥 일러스트 만들기
# ==========================================

# 국밥 사진이 없을 때 표시되는 그림입니다.
# SVG를 사용하므로 별도의 이미지 파일이 필요 없습니다.

bowl = """
<svg viewBox="0 0 240 190"
     aria-hidden="true"
     xmlns="http://www.w3.org/2000/svg">

    <!-- 그림자 -->
    <ellipse cx="121" cy="166"
             rx="101" ry="13"
             fill="#9a482b" opacity=".18"/>

    <!-- 따뜻한 김 -->
    <g stroke="#b64929"
       stroke-width="5"
       fill="none"
       stroke-linecap="round">

        <path d="M94 48q-10-9 0-18t0-17
                 M121 42q-10-9 0-18t0-17
                 M148 48q-10-9 0-18t0-17"/>
    </g>

    <!-- 뚝배기 받침 -->
    <rect x="69" y="146"
          width="102" height="21"
          rx="9" fill="#30201d"/>

    <!-- 뚝배기 몸통 -->
    <path d="M19 88Q32 162 120 160T221 88"
          fill="#49302a"/>

    <!-- 뚝배기 테두리 -->
    <ellipse cx="120" cy="88"
             rx="108" ry="37"
             fill="#251a19"/>

    <!-- 국물 -->
    <ellipse cx="120" cy="88"
             rx="96" ry="29"
             fill="#e99747"/>

    <ellipse cx="120" cy="92"
             rx="91" ry="25"
             fill="#ffcf76"/>

    <!-- 고기 -->
    <path d="M53 87l39-18 17 16-40 17z
             M120 98l49-24 17 14-46 21z"
          fill="#fff3d4"/>

    <!-- 대파 -->
    <g fill="none"
       stroke="#46704a"
       stroke-width="7">

        <ellipse cx="100" cy="97" rx="12" ry="6"/>
        <ellipse cx="132" cy="77" rx="11" ry="6"/>
        <ellipse cx="156" cy="93" rx="9" ry="5"/>

    </g>

    <!-- 고추 -->
    <path d="M78 78l18 5m14 2 17 7m48 4 13-6"
          stroke="#be391e"
          stroke-width="6"
          stroke-linecap="round"/>

    <!-- 뚝배기 광택 -->
    <path d="M53 123q16 14 45 17"
          stroke="#93604a"
          stroke-width="6"
          fill="none"
          stroke-linecap="round"/>

</svg>
"""


# ==========================================
# 7. 메뉴에 맞는 이미지 찾기
# ==========================================

def picture(name, width):

    # 메뉴 이름과 일치하는 사진을 찾습니다.
    path = photos.get(name)

    if path:
        try:
            url = photo_url(
                path,
                path.stat().st_mtime_ns,
                width
            )

            return f'<img alt="{name}" src="{url}">'

        except (OSError, ValueError, Image.DecompressionBombError):
            # 사진에 문제가 있으면 기본 그림을 사용합니다.
            pass

    # 사진이 없으면 기본 국밥 그림을 반환합니다.
    return bowl


# ==========================================
# 8. CSS를 이용한 웹페이지 디자인
# ==========================================

st.html("""
<style>

/* 전체 배경색 */
.stApp, header[data-testid="stHeader"] {
    background: #fff9ee;
    color: #32221e;
}

/* 화면 최대 너비와 여백 */
.stMainBlockContainer {
    max-width: 740px;
    padding: 4.5rem 1.1rem 3rem;
}

/* 카드 공통 디자인 */
.hero, .pick, .dish {
    color: #34221d;
    overflow: hidden;
    border-radius: 22px;
}

/* 상단 메인 배너 */
.hero {
    background: linear-gradient(
        110deg,
        #ffedc7,
        #ffd097
    );

    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 5%;
}

/* 배너의 국밥 그림 */
.hero svg {
    width: 35%;
    transform: rotate(-6deg);
}

/* 메인 제목 */
.hero h1 {
    font-size: clamp(25px, 6vw, 46px);
    letter-spacing: -0.06em;
    padding: 8px 0;
    color: #34221d;
}

/* 작은 강조 문구 */
.hero small, .pick small {
    font-weight: 800;
    color: #a3331b;
    letter-spacing: 0.08em;
}

/* 배너 설명 */
.hero span {
    font-size: 15px;
    color: #694336;
    word-break: keep-all;
}

/* 카테고리 글자 */
.stRadio label p, .stRadio legend {
    color: #422d26 !important;
    font-weight: 700;
}

/* 카테고리 버튼 배치 */
.stRadio [role=radiogroup] {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
}

/* 카테고리 버튼 디자인 */
.stRadio [role=radiogroup] label {
    background: white;
    border: 1px solid #e6d8c9;
    border-radius: 30px;
    justify-content: center;
    margin: 0;
    padding: 10px 0;
    cursor: pointer;
}

/* 기존 라디오 버튼의 원형 표시 숨기기 */
.stRadio [role=radiogroup] label>div:first-child {
    position: absolute;
    opacity: 0;
}

/* 선택된 카테고리 */
.stRadio label:has(input:checked) {
    background: #402921;
    border-color: #402921;
}

/* 선택된 카테고리 글자색 */
.stRadio label:has(input:checked) p {
    color: white !important;
}

/* 키보드로 선택할 때 테두리 표시 */
.stRadio label:focus-within {
    outline: 2px solid #ce613a;
}

/* 메뉴 뽑기 버튼 */
.stButton button, .stLinkButton a {
    min-height: 50px;
    border: 0;
    border-radius: 14px;
    color: white !important;
    background: #bc3c1d;
    box-shadow: 0 4px 10px #73331716;
}

/* 메뉴 뽑기 버튼에 마우스를 올렸을 때 */
.stButton button:hover {
    background: #982e16;
}

/* 네이버 지도 버튼 */
.stLinkButton a {
    background: #146641;
}

/* 네이버 지도 버튼에 마우스를 올렸을 때 */
.stLinkButton a:hover {
    background: #0b5031;
}

/* 버튼 글자 크기 */
.stButton button p, .stLinkButton a p {
    font-weight: 750;
    font-size: 17px;
}

/* 추천 결과 및 메뉴 카드 */
.pick, .dish {
    background: white;
    text-align: center;
    border: 1px solid #ecdfcf;
}

/* 추천 결과 카드 */
.pick {
    padding: 12px 12px 18px;
    box-shadow: 0 7px 22px #7333170c;
}

/* 음식 사진 공통 설정 */
.pick img, .dish img {
    width: 100%;
    object-fit: cover;
    display: block;
}

/* 추천된 음식 사진 */
.pick img {
    height: clamp(155px, 32vw, 255px);
    border-radius: 14px;
    margin-bottom: 14px;
}

/* 기본 국밥 그림 */
.pick svg {
    height: 118px;
    display: block;
    margin: auto;
}

/* 추천된 메뉴 이름 */
.pick strong {
    display: block;
    font-size: 36px;
    letter-spacing: -0.05em;
}

/* 메뉴 갤러리 배치 */
.shelf {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
}

/* 개별 음식 카드 */
.dish {
    border-radius: 15px;
    padding-bottom: 10px;
    font-weight: 700;
    font-size: 15px;
}

/* 갤러리 사진 크기 */
.dish img, .dish svg {
    height: 105px;
    width: 100%;
    margin-bottom: 8px;
}

/* 기본 그림 배경색 */
.dish svg {
    padding: 10px;
    background: #fff1d7;
}

/* 짝수 번째 카드 배경색 */
.dish:nth-child(even) svg {
    background: #edf2df;
}

/* 메뉴 목록 제목 */
.shelf-title {
    color: #402921;
    font-weight: 800;
    margin: 12px 0;
}

/* 스마트폰 화면에서의 디자인 */
@media(max-width: 540px) {

    .shelf {
        grid-template-columns: repeat(2, 1fr);
    }

    .hero span, .stRadio label p {
        font-size: 13px;
    }

    .hero svg {
        width: 32%;
    }
}

</style>
""")


# ==========================================
# 9. 상단 메인 배너 만들기
# ==========================================

st.html(f"""
<div class="hero">

    <div>
        <small>점심 한 그릇</small>

        <h1>오늘 뭐 먹지?</h1>

        <span>
            오늘은 뜨끈한 국밥 어때요?
        </span>
    </div>

    {bowl}

</div>
""")


# ==========================================
# 10. 마지막으로 뽑은 메뉴 저장하기
# ==========================================

# 처음 실행했을 때만 초기값을 설정합니다.
if "last_menu" not in st.session_state:
    st.session_state.last_menu = None


# ==========================================
# 11. 국밥 종류 선택하기
# ==========================================

category = st.radio(
    "국밥 종류",
    ["전체", *menus],
    horizontal=True,
    label_visibility="collapsed"
)


# ==========================================
# 12. 선택한 종류에 맞는 메뉴 준비하기
# ==========================================

if category == "전체":

    # 모든 메뉴를 하나의 리스트에 모읍니다.
    choices = []

    for group in menus.values():
        choices.extend(group)

else:

    # 선택한 종류의 메뉴만 가져옵니다.
    choices = menus[category]


# ==========================================
# 13. 메뉴 무작위 뽑기
# ==========================================

if st.button(
    "메뉴 뽑기",
    type="primary",
    width="stretch"
):

    # 직전에 뽑은 메뉴를 제외합니다.
    candidates = [
        name for name in choices
        if name != st.session_state.last_menu
    ]

    # 후보가 하나뿐이어서 모두 제외된 경우
    # 원래 메뉴 목록에서 다시 뽑습니다.
    st.session_state.last_menu = random.choice(
        candidates or choices
    )


# ==========================================
# 14. 추천 결과와 음식 사진 표시하기
# ==========================================

# 저장된 메뉴를 불러옵니다.
menu = st.session_state.last_menu

# 뽑힌 메뉴가 있을 때만 결과를 표시합니다.
if menu:

    st.html(f"""
    <div class="pick">

        {picture(menu, 1280)}

        <small>오늘의 한 그릇</small>

        <strong>{menu}</strong>

    </div>
    """)


    # ======================================
    # 15. 네이버 지도 검색 버튼
    # ======================================

    # 한글 메뉴 이름을 URL에 맞게 변환합니다.
    map_url = (
        "https://map.naver.com/p/search/"
        + quote(menu)
    )

    # 네이버 지도 검색 페이지를 엽니다.
    st.link_button(
        "네이버 지도에서 찾기",
        map_url,
        width="stretch"
    )


# ==========================================
# 16. 전체 메뉴 갤러리 만들기
# ==========================================

# 각 메뉴의 사진과 이름을 카드 형태로 만듭니다.
cards = "".join(
    f"""
    <div class="dish">

        {picture(name, 420)}

        {name}

    </div>
    """
    for name in choices
)

# 선택한 종류와 메뉴 개수를 표시합니다.
st.html(f"""
<div class="shelf-title">
    {category} 메뉴 · {len(choices)}가지
</div>

<div class="shelf">
    {cards}
</div>
""")