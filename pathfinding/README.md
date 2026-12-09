# 격자 지도에서 최단 경로 탐색 알고리즘 비교

고급알고리즘 개인 프로젝트 · 이현수

장애물이 있는 격자에서 BFS, 다익스트라, A*가 같은 최단 거리를 구하는지 확인하고 탐색량 감소가 실행 시간 단축으로 이어지는지 측정했다. 프로젝트 파일은 저장소의 `pathfinding/`에 있다.

## 주요 결과

- 203건에서 도달 여부와 거리가 모두 일치했다. 170건은 도달 가능했고 33건은 경로가 없었다.
- A*가 BFS보다 적은 칸을 처리한 118건 가운데 56건에서 실행 시간도 짧아졌다.
- 512×512, 차단 확률 30%에서 도달 가능한 6건의 지도별 BFS 시간 / A* 시간 비율 중앙값은 2.37이었다. 빈 지도에서는 세 방법의 확장 수가 같았다.

## 실행 방법

아래 명령은 **저장소 최상위**에서 시작한다. 이미 pathfinding 폴더 안이면 첫 줄을 생략한다. 측정 환경은 GitHub Codespaces, Linux, Python 3.13.5, AMD EPYC 7763이다. 그래프 작성에는 Matplotlib을 사용한다.

```bash
cd pathfinding
python3 -m venv /tmp/grid-env
source /tmp/grid-env/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest -v
python3 main.py --quick
python3 main.py
```

수업용 Debian 컨테이너에서 ensurepip 오류가 나면 관리자 터미널에서 아래 명령을 실행한 후 가상환경 생성부터 다시 진행한다. Python 버전이 다르면 해당 버전의 venv 패키지를 사용한다.

```bash
apt update
apt install -y python3.13-venv
```

새 터미널에서는 가상환경을 다시 활성화한다. 시험 실행은 demo에 저장하며 본실험과 분리한다. 기본 테스트는 5개이고 시험 실행은 19건이다.

### 제출된 기록으로 그림을 다시 만들거나 새로 측정하기

기존 results가 있으면 완료한 지도별 JSON을 재사용한다. 동일 환경에서 중단된 실험은 같은 명령으로 이어서 실행할 수 있다. 환경이 달라지면 기존 결과와 섞이지 않도록 프로그램이 중단된다.

**처음부터 12,180회를 새로 측정하려면** 저장소 최상위에서 다음 명령을 실행한다. 별도 임시 폴더에 코드를 복사하므로 제출된 결과가 유지된다. 위에서 설치한 가상환경을 사용한다.

```bash
cd "$(git rev-parse --show-toplevel)"
run_dir=$(mktemp -d)
cp pathfinding/*.py "$run_dir/"
echo "$run_dir"
(cd "$run_dir" && /tmp/grid-env/bin/python3 main.py)
```

출력된 임시 경로의 results에서 새 결과를 확인한다. Git 없이 ZIP을 풀었다면 첫 줄 대신 직접 저장소 최상위 폴더로 이동한다. 측정 시간은 실행 환경에 따라 달라진다.

## 코드와 실험 설계

| pathfinding 내부 파일 | 역할 |
|---|---|
| algorithms.py | FIFO 큐 기반 BFS, 최소 힙 기반 다익스트라와 A*, 경로 검증 |
| generate_maps.py | 무작위 지도 200건과 구조 지도 3건 생성 |
| test_algorithms.py | 예상 거리, 경로 유효성, h=0 비교 |
| main.py | 시간 측정, 확장 수와 최대 대기 길이 수집, 통계 요약 |
| visualize.py | 성능 그래프 및 탐색 경로 출력 |

시작과 목표는 왼쪽 위와 오른쪽 아래다. 상·우·하·좌 이동 비용은 모두 1이다. A*는 맨해튼 거리를 사용하고 두 힙 방식 모두 동률이면 삽입 순서를 따른다. 유효한 목표를 꺼낼 때 종료한다.

N은 32, 64, 128, 256, 512이고 차단 확률은 0%, 10%, 20%, 30%다. 조건마다 시드 0~9를 쓴다. 차단 확률이 0이면 같은 크기의 지도 10개는 동일하다. 128×128 통로, 우회벽, 차단벽도 비교한다.

방법 순서를 고정 시드로 섞고 3회 예열 후 20회 측정한다. 시간에는 초기화와 경로 복원이 포함된다. 지도 생성, 저장, 그림 및 확장 수 수집은 제외한다. 지도별 시간 중앙값을 구한 뒤 도달 여부별로 중앙값과 사분위 범위를 구한다. 확장 수는 목표를 포함하며 오래된 항목은 제외한다. 대기 길이는 중복을 포함하며 바이트 단위가 아니다.

## 결과 파일

| pathfinding/results 내부 | 내용 |
|---|---|
| environment.json | 실행 환경 |
| maps/ 및 runs/ | 지도와 지도별 측정 기록 |
| measurements.csv | 지도별 원시 시간(ns), 중앙값(ms), 거리, 확장 수, 최대 대기 길이 |
| summary.csv | 조건별 통계, 도달률, 사분위수 |
| figures/ | 그림 10개. 음영은 Q1~Q3이며 No maps는 관측이 없는 조건이다. |

## 출처와 AI 사용

[수업 템플릿](https://github.com/lec-algorithm/algorithm-env)을 사용했다. 탐색 구현에는 Python 표준 라이브러리 deque와 heapq를 사용했다. ChatGPT에 실험 설계와 Python 구현, 검증, 시각화, 환경 설정, 결과 해석과 문서 초안 작성을 요청했다. 작성자는 Codespaces에서 직접 테스트와 실험을 실행했다. 자세한 내역은 제출 보고서에 기재했다.
