# 프로젝트 3 · 분리수거 로봇의 판단 정책 설계

“캔을 집어 달라”는 주문이 들어왔는데 카메라에는 다른 물체가 보일 수 있다. 이번 과제는 이때 로봇이 집을지, 멈출지, 다시 관측할지를 결정하는 함수를 만드는 것이다. Isaac Sim에서 촬영한 세 장면의 사진, 모델 출력, 깊이 측정값을 사용한다. 주문은 실습용으로 따로 만들었다.

## 1. 처음 실행하기

수강생은 시작 전에 GitHub 계정으로 이 저장소가 열리는지 확인한다. Git과 Python 3.10 이상이 필요하다. 기본 실습은 Python 표준 라이브러리와 저장된 관측을 사용하므로 GPU, ROS 2, Isaac Sim 설치 없이 실행할 수 있다.

GitHub에 등록한 SSH 키를 사용하는 경우 터미널에서 다음을 실행한다.

```bash
git clone git@github.com:SpartaPA/project3-recycling-policy-lab.git
cd project3-recycling-policy-lab
python3 --version
python3 run_case.py 01 --inspect
```

HTTPS 인증을 쓰는 경우 첫 줄을 `git clone https://github.com/SpartaPA/project3-recycling-policy-lab.git`로 바꾼다. Windows에서 Python Launcher를 사용하면 `python3` 대신 `py -3`을 쓴다. 비공개 저장소이므로 복제할 때 ‘Repository not found’가 뜨면 브라우저에서 같은 계정으로 저장소가 열리는지 먼저 확인한다.

| 명령 또는 파일 | 확인할 내용 |
|---|---|
| `python3 run_case.py 01 --inspect` | 터미널의 JSON에서 주문(request), 관측(observation), 행동 후보(action)를 찾는다. |
| [01/front.png](observations/01/front.png) · [01/object.png](observations/01/object.png) | 전방 영상과 물체 확대 영상을 나란히 본다. 각 영상에서 볼 수 있는 근거와 JSON에서만 알 수 있는 값을 적는다. |
| `python3 run_case.py 01` | 처음에는 “exercise.py에 팀의 decide 함수를 구현하세요.”가 뜬다. 입력 파일을 읽고 아직 비어 있는 함수까지 호출했다는 뜻이다. |
| `python3 run_case.py 02` · `python3 run_case.py 03` | 구현 후 같은 정책을 다른 주문과 관측에 적용한다. 각 실행은 독립된 한 회차다. |

## 2. 코딩을 시작할 위치

[run_case.py](run_case.py)는 장면 번호로 입력을 읽고 [exercise.py](exercise.py)의 `decide(request, observation, action)`를 호출한다. 이 함수에 팀의 판단 기준을 작성한다. 파일을 어떻게 나눌지, 두 전략을 어떻게 바꿔 실행할지는 팀에서 정한다. 반환값은 터미널에 JSON으로 표시된다. 현재 실행기는 저장된 관측 한 건만 읽으므로 `reobserve`를 반환해도 카메라가 자동으로 다시 촬영되지는 않는다.

코드를 작성하기 전에 아래 표에서 입력값의 의미와 단위를 확인한다. [설계 안내](architecture-guide.md)를 보면서 두 전략이 어떤 상황에서 실패할지 [팀 설계서](팀-설계서.md)에 먼저 적는다.

## 함수의 입력과 반환값

| 입력 | 의미 |
|---|---|
| request | 주문한 종류. can, bottle, carton 중 하나 |
| observation.logits | can, bottle, carton 순서의 RGB 모델 점수 |
| observation.description_labels | 영상 설명에서 추출한 후보 목록 |
| observation.height_m | 깊이 영상에서 추정한 높이(m). 세 물체의 기준 높이는 캔 0.134 m, 페트병 0.210 m, 종이팩 0.095 m |
| action | VLA가 제안한 차체 속도 2개(m/s, rad/s), 팔 관절 4개(rad), 그리퍼 열림 목표 1개(m) |

함수는 세 항목을 담은 딕셔너리를 반환한다. `status`는 결정(`execute`, `hold`, `reobserve`), `opening_m`은 그리퍼를 열 너비(m), `reason`은 그렇게 결정한 이유다. 실행할 때만 허용 범위 0.012~0.019 m 안의 그리퍼 목표를 반환한다. 보류·재관측일 때는 opening_m에 None을 넣는다. 측정값이 빠졌거나 숫자가 유효하지 않은 경우도 처리한다. 이 실습은 장치에 명령을 보내기 직전까지 다룬다.

## 팀 과제

1. 세 장면에서 신호가 일치하거나 충돌하는 부분을 기록한다. 두 전략을 세우고, 다른 물체를 집는 경우와 집을 수 있는데도 멈추는 경우를 고려해 각 전략의 장단점과 예상 실패를 **실행 전에** 적는다.
2. 구성도와 정상일 때와 실패했을 때의 호출 순서를 그린다. VLM의 관측 근거와 VLA의 행동 후보를 어느 모듈이 결합할지, 데이터 단위·오류 처리·재관측 종료 조건을 정한다.
3. `decide()`와 여기서 호출할 함수를 작성한다. 두 전략을 동일 입력으로 비교할 수 있게 한다. 파일명·장면 번호를 판정 근거로 쓰지 않는다.
4. 관측 누락, 다른 종류의 주문, 허용 범위 경계와 범위 이탈을 시험한다. 팀이 설계한 반례도 두 건 이상 추가한다. 실측과 가상 입력을 구분하고, 두 전략의 정상 실행·잘못된 실행·보류 횟수를 기록한다.
5. 실패 사례 하나에 대해 입력, 중간 판단, 출력, 수정 근거, 재시험 결과를 제시한다.

## 제출물

팀 소스 코드와 실행 명령, 팀 설계서, 테스트 코드, 두 전략의 결과 비교표를 제출한다.
