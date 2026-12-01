# 🐺 늑돌이 비서실

아빈님의 AI 비서실 현황판 — 스레드·블로그·체험단·부업 수입을 한눈에 보는 모바일 대시보드입니다.

- **주소**: https://jjimi092703-bot.github.io/
- **아이폰 홈 화면 추가**: 사파리에서 열기 → 공유 → "홈 화면에 추가"

## 데이터 갱신 방법

화면의 모든 내용은 `data.json`에서 옵니다. 이 파일만 고쳐서 푸시하면 사이트가 바로 갱신됩니다.

```bash
# data.json 수정 후
git add data.json && git commit -m "update: 오늘 현황" && git push
```

- `index.html`에는 같은 내용의 오프라인 fallback이 내장되어 있어, `data.json`을 바꾼 뒤에는
  fallback도 함께 맞춰 주면 좋습니다(`index.html`의 `<script id="fallback-data">` 블록).
- 공개 저장소이므로 **실명·주소·전화번호·계정 ID/비밀번호·가족 이름은 넣지 않습니다.**

## 구조

```
index.html    # 📊 현황판 화면 (CSS/JS 포함, 단일 파일)
drafts.html   # 📝 원고 창고 — 원클릭 복사 페이지
data.json     # 현황판에 표시되는 모든 내용
drafts.json   # 원고 창고에 표시되는 모든 원고(제목·본문 블록·썸네일·해시태그)
assets/       # 늑돌이 일러스트, 홈 화면 아이콘, og 이미지, 원고 썸네일
```

## 원고 창고(drafts.html)에 원고 추가하기

`drafts.json`의 `drafts` 배열에 객체 하나를 추가하고 푸시하면 사이트에 바로 나옵니다.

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
- 원고 창고는 검색 노출을 막아두었지만(`noindex`) **주소를 아는 사람은 볼 수 있는 공개 페이지**입니다.
  발행이 끝난 원고는 `drafts.json`에서 빼고 푸시하면 바로 비워집니다.
- `drafts.html?debug=1`로 열면 `window.__drafts.bodyHtml(draft)`로 복사되는 HTML을 확인할 수 있습니다.

