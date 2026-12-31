# ==========================================
# 1. 필요한 라이브러리 불러오기
# ==========================================

import math
import random
import time
import streamlit as st


# ==========================================
# 2. 웹페이지 기본 설정
# ==========================================

st.set_page_config(
    page_title="업다운 게임",
    page_icon="🎯"
)


# ==========================================
# 3. 난이도별 게임 설정
# ==========================================

# 앞의 숫자는 도전 기회, 뒤의 숫자는 제한 시간(초)
LEVELS = {
    "쉬움": (10, 60),
    "보통": (7, 45),
    "어려움": (5, 30)
}

# 게임 정보를 저장하는 공간
state = st.session_state


# ==========================================
# 4. 새로운 게임 시작 함수
# ==========================================

def new_game(start=False):

    # 선택한 난이도의 기회와 제한 시간 가져오기
    state.limit, state.seconds = LEVELS[state.level]

    # 1부터 100까지 무작위 정답 생성
    state.answer = random.randint(1, 100)

    # 도전 횟수 초기화
    state.attempts = 0

    # 도전 기록 초기화
    state.history = []

    # 숫자 입력창 초기화
    state.guess = None

    # 게임 상태 초기화
    state.status = "진행"

    # 제한 시간 초기화
    state.deadline = None

    # 타임어택 모드 설정
    if state.mode == "타임어택":

        if start:

            # 현재 시간에 제한 시간을 더해 종료 시간 설정
            state.deadline = (
                time.monotonic() + state.seconds
            )

        else:

            # 게임 시작 버튼을 누를 때까지 대기
            state.status = "대기"


# ==========================================
# 5. 제한 시간 초과 확인 함수
# ==========================================

def expired():

    return (
        state.status == "진행"
        and state.deadline is not None
        and time.monotonic() >= state.deadline
    )


# ==========================================
# 6. 정답 확인 함수
# ==========================================

def check_guess():

    # 제한 시간이 끝났는지 확인
    if expired():
        state.status = "시간 초과"
        return

    # 사용자가 입력한 숫자 가져오기
    number = state.guess

    # 숫자가 없거나 게임이 끝났으면 중단
    if number is None or state.status != "진행":
        return

    # 입력한 숫자가 정답보다 작을 때
    if number < state.answer:

        hint = "UP"

    # 입력한 숫자가 정답보다 클 때
    elif number > state.answer:

        hint = "DOWN"

    # 정답을 맞혔을 때
    else:

        hint = "정답"
        state.status = "성공"

    # 도전 횟수 1회 증가
    state.attempts += 1

    # 입력한 숫자와 힌트를 기록에 저장
    state.history.append({
        "회차": state.attempts,
        "숫자": number,
        "힌트": hint
    })

    # 기회를 모두 사용했는지 확인
    if (
        state.attempts == state.limit
        and state.status != "성공"
    ):
        state.status = "기회 소진"


# ==========================================
# 7. 타임어택 실시간 타이머
# ==========================================

# 1초마다 타이머 부분만 다시 실행합니다.
@st.fragment(run_every=1)
def countdown():

    # 게임이 진행 중인지 확인
    if state.status != "진행" or state.deadline is None:
        return

    # 남은 시간을 계산하고 올림 처리
    left = math.ceil(
        state.deadline - time.monotonic()
    )

    # 제한 시간이 끝났을 때
    if left <= 0:

        state.status = "시간 초과"

        # 전체 화면을 다시 실행
        st.rerun()

    # 남은 시간을 진행 바로 표시
    st.progress(
        left / state.seconds,
        text=f"⏱️ 남은 시간 {left}초"
    )


# ==========================================
# 8. 게임 제목과 안내 문구
# ==========================================

st.title("🎯 업다운 게임")

st.write(
    "1부터 100까지의 숫자 중 정답을 찾아보세요."
)

st.caption(
    "난이도나 모드를 바꾸면 현재 기록이 초기화됩니다."
)


# ==========================================
# 9. 난이도 선택
# ==========================================

st.radio(
    "난이도",
    list(LEVELS),
    index=1,
    horizontal=True,
    key="level",
    on_change=new_game
)


# ==========================================
# 10. 게임 모드 선택
# ==========================================

st.radio(
    "게임 모드",
    ["기본", "홀짝", "타임어택"],
    horizontal=True,
    key="mode",
    on_change=new_game
)


# ==========================================
# 11. 최초 실행 시 게임 초기화
# ==========================================

# 처음 접속했을 때만 새 게임 생성
if "status" not in state:
    new_game()

# 시간 초과 여부 확인
if expired():
    state.status = "시간 초과"


# ==========================================
# 12. 남은 기회를 하트로 표시
# ==========================================

# 남은 기회 계산
remaining = state.limit - state.attempts

# 남은 기회를 숫자로 표시
st.write(
    f"**남은 기회 {remaining} / {state.limit}**"
)

# 남은 기회는 빨간 하트
# 사용한 기회는 흰색 하트
st.write(
    "❤️" * remaining
    + "🤍" * state.attempts
)


# ==========================================
# 13. 홀짝 모드
# ==========================================

if state.mode == "홀짝":

    # 정답을 2로 나누어 홀수와 짝수 판별
    if state.answer % 2 == 0:

        parity = "짝수"

    else:

        parity = "홀수"

    # 홀짝 힌트 표시
    st.info(
        f"💡 정답은 **{parity}**입니다."
    )


# ==========================================
# 14. 타임어택 모드
# ==========================================

elif state.mode == "타임어택":

    # 게임 시작 전 대기 화면
    if state.status == "대기":

        st.write(
            f"시작 버튼을 누르면 "
            f"{state.seconds}초 동안 도전할 수 있어요."
        )

        # 게임 시작 버튼
        st.button(
            "게임 시작",
            type="primary",
            on_click=new_game,
            args=(True,)
        )

        # 게임 시작 전에는 아래 코드를 실행하지 않음
        st.stop()

    # 게임이 진행 중이면 타이머 실행
    elif state.status == "진행":

        countdown()


# ==========================================
# 15. 숫자 입력창과 확인 버튼
# ==========================================

# 게임 종료 여부 확인
finished = state.status != "진행"

# 숫자를 입력하고 확인 버튼 또는 Enter로 제출
with st.form("game"):

    # 1부터 100까지 숫자 입력
    st.number_input(
        "예상 숫자",
        min_value=1,
        max_value=100,
        step=1,
        value=None,
        key="guess",
        disabled=finished
    )

    # 확인 버튼을 누르면 정답 확인 함수 실행
    submitted = st.form_submit_button(
        "확인",
        type="primary",
        on_click=check_guess,
        disabled=finished
    )


# 숫자를 입력하지 않았을 때 안내
if submitted and state.guess is None and not finished:

    st.warning("숫자를 먼저 입력해 주세요.")


# ==========================================
# 16. 게임 결과 및 힌트 표시
# ==========================================

# 정답을 맞혔을 때
if state.status == "성공":

    st.success(
        f"🎉 정답은 {state.answer}! "
        f"{state.attempts}번 만에 맞혔어요."
    )

# 기회 소진 또는 시간 초과
elif finished:

    st.error(
        f"{state.status}! "
        f"정답은 {state.answer}입니다."
    )

# 게임 진행 중 힌트 표시
elif state.history:

    # 가장 최근에 받은 힌트 확인
    if state.history[-1]["힌트"] == "UP":

        st.info(
            "⬆️ UP! 정답은 더 큰 숫자예요."
        )

    else:

        st.warning(
            "⬇️ DOWN! 정답은 더 작은 숫자예요."
        )


# ==========================================
# 17. 다시 하기 버튼
# ==========================================

# 현재 난이도와 게임 모드를 유지하면서 재시작
st.button(
    "다시 하기",
    on_click=new_game,
    args=(True,)
)


# ==========================================
# 18. 도전 기록 표시
# ==========================================

# 도전 기록이 있을 때만 표 표시
if state.history:

    st.subheader("도전 기록")

    st.dataframe(
        state.history,
        hide_index=True
    )