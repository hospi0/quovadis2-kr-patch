# 쿼바디스2 - 혹성강습 오반 레이 (새턴 JP 2장) 한글화

## 내려받기
- 최신 **v0.8** — [릴리즈](https://github.com/hospi0/quovadis2-kr-patch/releases/latest)에서 `QuoVadis2_KR_v0.8.zip`
- 대상: `QuoVadis 2 - Wakusei Kyoushuu Ovan Rei (Japan)` 2장 (장마다 트랙 2개)
  - 1장 트랙 1 — 원본md5 `913FC7D76B0763DD48616509B3203314` → 패치md5 `FEF276B3137AFC18C31C2D899777443B`
  - 2장 트랙 1 — 원본md5 `BD284547A5D07C7ED7971DF222AC8E5C` → 패치md5 `47628AA2CCF8E7FD5ECEF36200590620`
  - 트랙 2(오디오)·cue 는 원본 그대로

### 실기 테스트용 — v0.8-test1 (정식 배포판 아님)
- [v0.8-test1](https://github.com/hospi0/quovadis2-kr-patch/releases/tag/v0.8-test1): 미션 결과 화면 목록 글자가 겹쳐 나온다는 실기 제보에 대한 수정을 넣은 판입니다. **아직 실기로 확인되지 않았습니다.** 그냥 즐기실 분은 v0.8 을 쓰세요.
  - 1장 트랙 1 패치md5 `29E15A5B6DA5FCFB6E6A303CF1DF014F` · 2장 트랙 1 패치md5 `04E36396452E2D1AB7AAF62499FB62CA` (원본은 위와 같음)

## 바뀌는 것
- 미션 중 음성 대사 자막(고정 대사·랜덤 공격/피격 대사, 말하는 사람 쪽 화면 위/아래)
- 이야기 동영상 12개 자막
- 브리핑·막간 글, 메뉴·시스템·전투 HUD 그림 글자, 배경 그림 글자, 옵션
- 병사 소개 51명, 병사·적 이름, 무기·장비 이름(8×8 동적 글자 훅 + 메뉴 16×16 글꼴)
- 타이틀 화면

## 작업 저장소
- 인계·빌드 절차: **`docs/00_이어하기.md`** 부터.
- 번역 TSV: `work/text/voice_ko.tsv`(음성 자막) · `pages_ko.tsv`(브리핑·막간 글) · `ui_ko.tsv`·`gfx2_ko.tsv`(그림 글자) · `bio_ko.tsv`(병사 소개) · `kana_ko.tsv`(이름·무기), 동영상 자막 `work/movie/movie_subs.tsv`
- 빌드 `QV_OUT=work/out_now python tools/build.py` → 배포 묶음 `python tools/make_dist.py`
- ROM·빌드 결과물은 들어 있지 않다.
