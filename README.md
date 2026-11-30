# 프로젝트 3 · 분리수거 로봇의 판단 정책 설계

로봇이 물품을 집기 전에 실행·보류·재관측을 결정하는 정책을 팀이 설계하고 구현한다. 재료는 Isaac Sim에서 얻은 세 장면의 전방 영상, 물체 확대 영상, 모델 출력과 깊이 측정값이다. 주문은 실습을 위해 구성했다. 요청과 실제 물체는 다를 수 있다.

## 1. 처음 실행하기

준비물은 저장소 읽기 권한이 있는 GitHub 계정, Git, Python 3.10 이상이다. 기본 실습은 Python 표준 라이브러리와 저장된 관측을 사용하므로 GPU, ROS 2, Isaac Sim 설치 없이 실행할 수 있다.

GitHub에 등록한 SSH 키를 사용하는 경우 터미널에서 다음을 실행한다.

```bash
git clone git@github.com:SpartaPA/project3-recycling-policy-lab.git
cd project3-recycling-policy-lab
python3 --version
python3 run_case.py 01 --inspect
```

HTTPS 인증을 쓰는 경우 첫 줄을 `git clone https://github.com/SpartaPA/project3-recycling-policy-lab.git`로 바꾼다. Windows에서 Python Launcher를 사용하면 `python3` 대신 `py -3`을 쓴다. 비공개 저장소이므로 복제할 때 ‘Repository not found’가 뜨면 브라우저에서 같은 계정으로 저장소가 열리는지 먼저 확인한다.

| 실행 또는 열 파일 | 확인할 내용 |
|---|---|
| `python3 run_case.py 01 --inspect` | 터미널의 JSON에서 주문(request), 관측(observation), 행동 후보(action)를 찾는다. |
| [01/front.png](observations/01/front.png) · [01/object.png](observations/01/object.png) | 전방 영상과 물체 확대 영상을 나란히 본다. 각 영상에서 볼 수 있는 근거와 JSON에서만 알 수 있는 값을 적는다. |
| `python3 run_case.py 01` | 처음에는 “exercise.py에 팀의 decide 함수를 구현하세요.”가 뜬다. 여기까지 오면 설치와 입력 읽기가 끝난 것이다. |
| `python3 run_case.py 02` · `python3 run_case.py 03` | 구현 후 같은 정책을 다른 주문과 관측에 적용한다. 각 실행은 독립된 한 회차다. |

## 2. 코딩을 시작할 위치

[run_case.py](run_case.py)는 장면 번호로 입력을 읽고 [exercise.py](exercise.py)의 `decide(request, observation, action)`를 호출한다. 팀은 이 함수를 시작점으로 구현한다. 내부 모듈 구성과 전략 선택 방식은 팀이 정한다. 함수가 반환한 사전은 터미널에 JSON으로 출력된다. 현재 실행기는 저장된 관측 한 건만 읽으므로 `reobserve`를 반환해도 카메라가 자동으로 다시 촬영되지는 않는다.

**추천 작업 순서**　① 아래 입력 계약 확인 → ② [아키텍처 읽기·설계 안내](architecture-guide.md)에 따라 설계 → ③ [팀 설계서](팀-설계서.md)에 시험 전 가설 기록 → ④ 구현 및 두 전략 비교. 안내 문서의 구성도에서 팀이 채워야 할 범위를 확인할 수 있다.

## 입력과 출력 계약

| 입력 | 의미 |
|---|---|
| request | 주문한 종류. can, bottle, carton 중 하나 |
| observation.logits | can, bottle, carton 순서의 RGB 모델 점수 |
| observation.description_labels | 영상 설명에서 추출한 후보 목록 |
| observation.height_m | 깊이 영상에서 추정한 높이(m). 세 물체의 기준 높이는 캔 0.134 m, 페트병 0.210 m, 종이팩 0.095 m |
| action | VLA가 제안한 차체 속도 2개(m/s, rad/s), 팔 관절 4개(rad), 그리퍼 열림 목표 1개(m) |

팀의 진입점은 exercise.py의 decide(request, observation, action)이다. 반환 사전에는 status(execute, hold, reobserve 중 하나), opening_m, reason을 담는다. 실행할 때만 허용 범위 0.012~0.019 m 안의 그리퍼 목표를 반환한다. 보류·재관측일 때는 opening_m에 None을 넣는다. 누락·비정상 수치도 처리한다. 이 실습은 장치에 명령을 보내기 직전까지 다룬다.

## 팀 과제

1. 세 장면에서 신호가 일치하거나 충돌하는 부분을 기록한다. 두 전략을 세우고, 오집기와 과도한 보류의 비용을 고려해 각각의 장단점과 예상 실패를 **실행 전에** 적는다.
2. 구성도와 정상·실패 시퀀스를 그린다. VLM의 관측 근거와 VLA의 행동 후보를 어느 모듈이 결합할지, 데이터 단위·오류 처리·재관측 종료 조건을 정한다.
3. 공통 진입점 뒤의 모듈을 직접 작성한다. 두 전략을 동일 입력으로 비교할 수 있게 한다. 파일명·장면 번호를 판정 근거로 쓰지 않는다.
4. 관측 누락, 다른 종류의 주문, 허용 범위 경계와 범위 이탈을 시험한다. 팀이 설계한 반례도 두 건 이상 추가한다. 실측과 가상 입력을 구분하고, 두 전략의 정상 실행·잘못된 실행·보류 횟수를 기록한다.
5. 실패 사례 하나에 대해 입력, 중간 판단, 출력, 수정 근거, 재시험 결과를 제시한다.

**제출**　팀 소스와 실행 명령, 작성한 팀 설계서, 테스트 코드, 두 전략의 결과 비교표. 팀-설계서.md를 복사해 사용한다.
