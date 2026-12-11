# 어쩌다 갓생 글 모음 (허브 사이트)

네이버 블로그 '어쩌다 갓생'(https://blog.naver.com/las_by)의 발행 글을 주제별로 모아
제목, 발행일, 짧은 소개, 원문 링크만 보여 주는 정적 사이트입니다. GitHub Pages용.

## 다시 만들기
1. 새 글이 발행되면 posts.json에 항목을 추가합니다.
   (title, date YYYY-MM-DD, datetime, url, category, summary 1~2문장)
2. `python3 build.py` 실행. 주소가 정해졌으면 `python3 build.py --base-url https://아이디.github.io/`
   또는 build.py 맨 위의 BASE_URL 한 줄을 바꿉니다.
3. 폴더 전체를 저장소에 올립니다(.nojekyll, <키>.txt 포함).
4. 배포 뒤 키 파일이 열리면 `./indexnow.sh` 로 IndexNow에 알립니다.

build.py는 발행일이 오늘(한국 시간)보다 뒤인 항목은 자동으로 뺍니다.
IndexNow 키는 indexnow_key.txt에 저장되고, 다시 빌드해도 같은 키를 씁니다.
