from pathlib import Path
import sqlite3
import streamlit as st

# ======================================
# 페이지 기본 설정
# ======================================

st.set_page_config(
    page_title="원희가 누구냐면",
    page_icon="😎",
    layout="centered"
)

folder = Path(__file__).resolve().parent
db = folder / "guestbook.db"


# ======================================
# 페이지 디자인
# ======================================

st.html("""
<style>
    .stApp {
        background: #F0F4F8;
        color: #1E3A5F;
    }

    h1, h3 {
        color: #1E3A5F !important;
    }

    h1 {
        text-align: center;
    }

    .stTabs [role=tab] {
        flex: 1;
        color: #1E3A5F;
        height: 55px;
    }

    .stTabs [aria-selected=true] {
        background: #DCE8FF;
        border-radius: 12px;
    }

    .card {
        background: white;
        border-radius: 16px;
        padding: 18px;
        text-align: center;
        font-weight: bold;
        box-shadow: 0 4px 12px #18385712;
        margin: 6px 0;
        transition: 0.3s;
    }

    .card:hover {
        transform: translateY(-5px);
        background: #E0EDFF;
    }

    .bio {
        text-align: left;
        font-size: 20px;
        line-height: 2.3;
    }

    .grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
    }

    [data-testid=stImage] img {
        border-radius: 20px;
    }

    @media(max-width:540px) {
        .grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }
</style>
""")


# ======================================
# 메인 제목
# ======================================

st.title("원희가 누구냐면")


# ======================================
# 프로필 사진 및 기본 정보
# ======================================

left, right = st.columns(
    [1, 1.3],
    vertical_alignment="center"
)

with left:

    for filename in (
        "profile.png",
        "profile.jpg",
        "profile.jpeg"
    ):

        if (folder / filename).is_file():

            st.image(
                str(folder / filename),
                width="stretch"
            )

            break

    else:

        st.html("""
        <div class="card" style="font-size:80px">
            😎
        </div>
        """)


with right:

    st.html("""
    <div class="card bio">
        👤 이름　조원희<br>
        🎂 나이　25세<br>
        📏 키　188cm<br>
        ⚖️ 몸무게　87kg
    </div>
    """)


st.divider()


# ======================================
# 탭 만들기
# ======================================

family, school, hobby, guest = st.tabs([
    "가족",
    "학력",
    "취미",
    "방명록"
])


# ======================================
# 첫 번째 탭 : 가족
# ======================================

with family:

    st.subheader("👨‍👩‍👦‍👦 우리 가족")

    st.html("""
    <div class="card">
        <div style="font-size:25px">
            👩 엄마　❤️　👨 아빠
        </div>
    </div>

    <center style="font-size:30px">
        ↓
    </center>

    <div class="card">
        <div style="font-size:25px">
            👦 형　　 😎 나 (조원희)
        </div>
    </div>
    """)

    st.success(
        "❤️ 매우매우매우매우매우 화목한 가족임!"
    )


# ======================================
# 두 번째 탭 : 학력
# ======================================

with school:

    st.subheader("🎓 나의 학력")

    schools = [
        "🏫 백석초등학교",
        "🏫 백마중학교",
        "🏫 백신고등학교",
        "🎓 한성대학교"
    ]

    st.html(
        "<center style='font-size:25px'>↓</center>".join(
            f'<div class="card">{s}</div>'
            for s in schools
        )
    )


# ======================================
# 세 번째 탭 : 취미
# ======================================

with hobby:

    st.subheader("🎮 나의 취미")

    items = [
        "🏋️ 웨이트 트레이닝",
        "🏃 러닝",
        "🧗 클라이밍",
        "🎬 영화 보기",
        "📚 만화책 보기",
        "🎮 게임하기"
    ]

    cards = "".join(
        f'<div class="card">{item}</div>'
        for item in items
    )

    st.html(
        f'<div class="grid">{cards}</div>'
    )

    st.divider()

    # 음악 듣기
    st.subheader("🎧 음악 듣기")

    video = folder / "music.mp4"

    if video.is_file():

        st.video(str(video))

    elif clip := st.file_uploader(
        "영상 선택",
        type=["mp4"]
    ):

        st.video(clip)

    st.link_button(
        "▶ YouTube에서 감상하기",
        "https://www.youtube.com/watch?v=GdoNGNe5CSg",
        use_container_width=True
    )


# ======================================
# 방명록 데이터 저장 함수
# ======================================

def save():

    note = st.session_state.wall.post

    if not isinstance(note, dict):
        return

    slot = note.get("slot")
    color = note.get("color")
    name = note.get("name")
    msg = note.get("msg")

    # 입력값 검사
    if not (
        type(slot) is int
        and 0 <= slot < 100000
        and type(color) is int
        and 0 <= color < 4
        and isinstance(name, str)
        and len(name) <= 12
        and isinstance(msg, str)
        and 0 < len(msg.strip()) <= 80
    ):

        st.error("이름과 내용을 확인해 주세요.")
        return

    # 데이터베이스에 저장
    with sqlite3.connect(db) as conn:

        conn.execute("BEGIN IMMEDIATE")

        # 다른 사람이 먼저 붙인 자리인지 확인
        if conn.execute(
            "SELECT 1 FROM notes WHERE slot=?",
            (slot,)
        ).fetchone():

            slot = conn.execute(
                "SELECT MAX(slot)+1 FROM notes"
            ).fetchone()[0]

        conn.execute(
            "INSERT INTO notes VALUES (?,?,?,?)",
            (
                slot,
                color,
                name.strip() or "익명",
                msg.strip()
            )
        )

    st.toast(
        "포스트잇을 붙였어요!",
        icon="📌"
    )


# ======================================
# 포스트잇 방명록 컴포넌트
# ======================================

board = st.components.v2.component(

    "sticky_board",

    # HTML 구조
    html="""
    <div id="tray"></div>
    <div id="board"></div>
    """,

    # 포스트잇 및 보드 디자인
    css="""

    * {
        box-sizing: border-box;
        color: #29334C;
        font: inherit;
    }

    #tray {
        display: flex;
        gap: 14px;
        padding: 12px 5px 20px;
    }

    button {
        cursor: pointer;
        border: 0;
        border-radius: 7px;
        padding: 8px;
    }

    #tray button {
        width: 58px;
        height: 53px;
        font-size: 24px;
        touch-action: none;
        cursor: grab;
        user-select: none;
        position: relative;
        box-shadow: 0 4px 5px #0002;
    }

    #tray button:active {
        cursor: grabbing;
    }

    #board {
        display: grid;
        grid-template-columns:
            repeat(auto-fit, minmax(min(145px, 100%), 1fr));

        gap: 12px;
        padding: 16px;
        border: 6px solid #B48560;
        border-radius: 16px;

        background:
            radial-gradient(
                #B78F69 1px,
                transparent 1px
            ) 0 0 / 10px 10px,
            #E7C59E;
    }

    .empty {
        min-height: 145px;
        border: 2px dashed #996D49;
        background: #FFFFFF22;
        font-size: 25px;
    }

    .over,
    .empty:hover {
        background: #FFFFFFCC;
        transform: scale(0.97);
    }

    article,
    form {
        padding: 12px;
        box-shadow: 1px 5px 8px #44222233;
        min-height: 145px;
        overflow-wrap: anywhere;
        animation: pop 0.28s ease-out;
    }

    article {
        white-space: pre-wrap;
        font-size: 15px;
        line-height: 1.5;
    }

    strong {
        display: block;
        margin-bottom: 10px;
        font-weight: bold;
    }

    input,
    textarea {
        width: 100%;
        background: #FFFFFF99;
        border: 0;
        padding: 6px;
        margin-bottom: 6px;
        border-radius: 5px;
    }

    textarea {
        height: 85px;
        resize: vertical;
    }

    form button {
        background: #243857;
        color: white;
        font-size: 14px;
    }

    @keyframes pop {

        from {
            transform: scale(1.1) rotate(-4deg);
        }

        to {
            transform: scale(1) rotate(0deg);
        }
    }

    """,

    # 드래그 및 방명록 작성 기능
    js="""

    export default function({
        parentElement: root,
        data,
        setTriggerValue
    }) {

        const tray = root.querySelector('#tray')

        const wall = root.querySelector('#board')

        // 포스트잇 색상
        const colors = [
            '#FFEC88',
            '#FFC4D9',
            '#BAF2D3',
            '#BCE4FF'
        ]

        // 저장된 방명록 불러오기
        const notes = new Map(
            data.map(row => [row[0], row])
        )

        let color = 0
        let editing = false


        // 방명록 작성 함수
        function write(cell, slot) {

            if (editing) return

            editing = true

            const form = document.createElement('form')

            form.style.background = colors[color]

            form.innerHTML = `
                <input
                    maxlength="12"
                    placeholder="닉네임 (익명)"
                >

                <textarea
                    required
                    maxlength="80"
                    placeholder="원희에게 한마디"
                ></textarea>

                <button>붙이기</button>

                <button type="button">
                    취소
                </button>
            `

            cell.replaceWith(form)

            form.querySelector('input').focus()


            // 취소 버튼
            form.lastElementChild.onclick = () => {

                form.replaceWith(cell)

                editing = false
            }


            // 붙이기 버튼
            form.onsubmit = e => {

                e.preventDefault()

                const msg = form
                    .querySelector('textarea')
                    .value.trim()

                if (!msg) return

                form.querySelector('button').disabled = true

                setTriggerValue('post', {

                    slot: slot,

                    color: color,

                    name: form
                        .querySelector('input')
                        .value,

                    msg: msg
                })
            }
        }


        // 보드 초기화
        wall.replaceChildren()

        const size = Math.max(
            6,
            Math.max(-1, ...notes.keys()) + 2
        )


        // 기존 포스트잇 및 빈칸 생성
        for (let i = 0; i < size; i++) {

            if (notes.has(i)) {

                const [, c, name, msg] = notes.get(i)

                const paper = document.createElement(
                    'article'
                )

                paper.style.background = colors[c]

                const title = document.createElement(
                    'strong'
                )

                title.textContent = '📌 ' + name

                paper.append(
                    title,
                    document.createTextNode(msg)
                )

                wall.append(paper)

            } else {

                const cell = document.createElement(
                    'button'
                )

                cell.className = 'empty'

                cell.textContent = '+'

                cell.onclick = () => write(cell, i)

                wall.append(cell)
            }
        }


        // 포스트잇 선택 영역
        tray.replaceChildren()

        colors.forEach((bg, i) => {

            const b = document.createElement('button')

            b.style.background = bg

            b.textContent = [
                '☀',
                '♥',
                '☘',
                '★'
            ][i]

            b.setAttribute(
                'aria-label',
                ['노랑', '분홍', '민트', '하늘'][i]
            )

            tray.append(b)


            // 색상 선택
            function select() {

                if (editing) return

                color = i

                for (const el of tray.children) {

                    el.style.outline =
                        el === b
                        ? '3px solid #30486F'
                        : ''
                }
            }

            if (i === 0) select()

            b.onclick = select


            // 드래그 시작
            b.onpointerdown = e => {

                if (editing) return

                select()

                b.setPointerCapture(e.pointerId)

                b.style.zIndex = 10

                let target


                // 마우스를 따라 포스트잇 이동
                b.onpointermove = p => {

                    b.style.transform =
                        'translate(' +
                        (p.clientX - e.clientX) +
                        'px,' +
                        (p.clientY - e.clientY) +
                        'px) rotate(-7deg)'

                    target = null

                    for (
                        const cell of
                        wall.querySelectorAll('.empty')
                    ) {

                        const r = cell.getBoundingClientRect()

                        const hit =
                            p.clientX >= r.left &&
                            p.clientX <= r.right &&
                            p.clientY >= r.top &&
                            p.clientY <= r.bottom

                        cell.classList.toggle('over', hit)

                        if (hit) target = cell
                    }
                }


                // 드래그 종료
                b.onpointerup = b.onpointercancel = p => {

                    b.onpointermove = null

                    b.style.transform = ''

                    b.style.zIndex = ''

                    if (target) {

                        target.classList.remove('over')

                        if (p.type === 'pointerup') {

                            target.click()
                        }
                    }
                }
            }
        })
    }

    """
)


# ======================================
# 네 번째 탭 : 방명록
# ======================================

with guest:

    st.subheader("📌 원희에게 한마디")

    st.write(
        "포스트잇을 빈칸에 끌어 놓거나, "
        "색을 고르고 ＋를 눌러 보세요."
    )

    st.caption(
        "다른 방문자도 볼 수 있어요. "
        "개인정보는 적지 마세요."
    )

    st.button("🔄 새 글 확인")

    # 데이터베이스 생성 및 불러오기
    with sqlite3.connect(db) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes(
                slot INTEGER PRIMARY KEY,
                color INTEGER,
                name TEXT,
                msg TEXT
            )
        """)

        rows = conn.execute("""
            SELECT *
            FROM notes
            ORDER BY slot
        """).fetchall()

    # 방명록 표시
    board(
        key="wall",
        data=rows,
        on_post_change=save
    )


# ======================================
# 페이지 하단
# ======================================

st.divider()

st.html("""
<center style="color:gray">
    Made by 조원희 😎
</center>
""")