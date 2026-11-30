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
index.html   # 화면 (CSS/JS 포함, 단일 파일)
data.json    # 화면에 표시되는 모든 내용
assets/      # 늑돌이 일러스트, 홈 화면 아이콘, og 이미지
```
