# 🐺 늑돌이 비서실

아빈님의 AI 비서실 — 스레드·블로그·체험단·부업 수입을 한눈에 보는 모바일 대시보드입니다.

- **주소**: https://jjimi092703-bot.github.io/
- **아이폰 홈 화면 추가**: 사파리에서 열기 → 공유 → "홈 화면에 추가"
- **잠금**: 비밀번호를 한 번 넣으면 이 브라우저에 저장되어, 현황판 ↔ 원고 창고를 옮기거나 다시 열어도 묻지 않습니다. 구석의 **🔒 잠그기**로 다시 잠글 수 있어요.

## 데이터는 암호화해서 올립니다

화면에 보이는 내용은 전부 **암호화된 파일**에서 옵니다. 평문(`data.json`, `drafts.json`)은 `.gitignore`로 저장소에 올라가지 않습니다.

| 로컬(작업용, 평문) | 저장소·사이트(암호문) | 화면 |
| --- | --- | --- |
| `data.json` | `data.enc.json` | 📊 현황판 |
| `drafts.json` | `drafts.enc.json` | 📝 원고 창고 |

암호 방식: **PBKDF2-HMAC-SHA256(300,000회, 16B salt) → AES-256-GCM(12B IV)**. 브라우저의 표준 Web Crypto API(`lock.js`)로 그 자리에서 풀기 때문에, 서버 없이도 암호문만으로는 내용을 볼 수 없습니다.

## 갱신 방법

```bash
# 1) 평문 파일만 고친다 (data.json / drafts.json)
# 2) 암호문을 다시 만든다
python3 encrypt.py "<비밀번호>"
# 3) 올린다
git add -A && git commit -m "update: 오늘 현황" && git push
```

- `encrypt.py`는 비밀번호를 파일에 담지 않습니다 — 인자(`python3 encrypt.py <비밀번호>`), 환경변수(`OFFICE_PASS=...`), 또는 실행 프롬프트로 받습니다.
- 암호화 직후 검증까지 하려면 `python3 encrypt.py "<비밀번호>" --check`
- 반복 횟수를 바꾸려면 `--iterations 400000` (100,000 이상). 브라우저는 파일에 적힌 값을 그대로 쓰므로 둘을 맞출 필요가 없습니다.
- **현황판 HTML에는 어떤 데이터도 들어 있지 않습니다.** 평문 파일이 없으면 화면은 잠금 화면만 보여 줍니다.

> ⚠️ 비밀번호가 4자리 숫자라, 암호문을 내려받아 무차별 대입하는 공격에는 강하지 않습니다. 주소를 아는 사람이 잠금 화면을 넘지 못하게 막아 주는 수준으로 보고, 더 단단히 잠그려면 더 긴 비밀번호로 바꾸세요(`encrypt.py`에 인자로 넘기면 됩니다).

## 구조

```
index.html        # 📊 현황판 화면 (CSS/JS 포함, 단일 파일)
drafts.html       # 📝 원고 창고 — 원클릭 복사 페이지
lock.js           # 🔒 잠금·복호화 (두 페이지 공통)
encrypt.py        # 평문 → 암호문 스크립트 (AES-256-GCM)
data.enc.json     # 현황판에 표시되는 모든 내용(암호문)
drafts.enc.json   # 원고 창고에 표시되는 모든 원고(암호문)
assets/           # 늑돌이 일러스트, 홈 화면 아이콘, og 이미지, 원고 썸네일
```

- 공개 저장소이므로 **실명·주소·전화번호·계정 ID/비밀번호·가족 이름은 넣지 않습니다.**

## 원고 창고(drafts.html)에 원고 추가하기

`drafts.json`의 `drafts` 배열에 객체 하나를 추가하고 `encrypt.py`를 다시 돌려 푸시하면 사이트에 바로 나옵니다.

```jsonc
{
  "id": "고유-id (카드 앵커: drafts.html#draft-<id>)",
  "blog": "my_mini_living" | "happy_jjimi",
  "blogLabel": "잡블로그 happy_jjimi",
  "date": "2026-12-01", "dateLabel": "12.01 (화)",
  "status": "발행 대기" | "복사 완료" | "작성 중",
  "statusTone": "wait" | "done" | "editing",
  "title": "확정 제목",
  "altTitles": ["다른 제목 후보"],
  "thumb": "assets/thumb_xxx.jpg",   // optional, 1:1
  "thumbName": "저장될 파일명.jpg",
  "hashtags": ["#태그"],
  "body": [ /* 블록 배열 */ ]
}
```

본문 블록(`body`)은 아래 6종을 씁니다.

| 블록 | 예 |
| --- | --- |
| 문단 | `{"t":"p","align":"left\|center","text":"본문 (**굵게** 지원)"}` |
| 인용구 | `{"t":"quote","text":"한 줄 인용"}` → 붙여넣으면 `blockquote` |
| 사진 자리 | `{"t":"photo","n":1,"hint":"상자 실물"}` |
| 요약표 | `{"t":"table","rows":[["제품명","값"]]}` |
| 콜아웃 | `{"t":"callout","title":"구매 전 참고할 점","text":"여러 줄은 \\n"}` |
| 링크 자리 | `{"t":"link","top":"✨🤍🩵 아래 링크 참고해주세요","label":"쇼핑커넥트 링크 자리"}` |

- 썸네일은 `assets/`에 1:1로 넣고 `thumb`에 경로를 적습니다.
- 원고 창고는 잠금 뒤에 있고 검색 노출도 막아두었지만(`noindex`), **비밀번호를 아는 사람은 볼 수 있습니다.**
  발행이 끝난 원고는 `drafts.json`에서 빼고 다시 암호화해 푸시하면 바로 비워집니다.
- `drafts.html?debug=1`로 열면 `window.__drafts.bodyHtml(draft)`로 복사되는 HTML을 확인할 수 있습니다.
