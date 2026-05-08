# DummyDataGenerator 명세서

## 1. 개요

테스트 환경에서 DB(JSON 파일들)를 더미 주문 데이터로 초기화하는 라이브러리.

---

## 2. 목적

- 테스트 실행 전 DB를 일관된 초기 상태로 만들기 위해 사용
- 매 호출마다 기존 데이터를 완전히 교체하여 테스트 간 데이터 오염 방지
- 다양한 Status와 필드 값을 가진 주문 데이터를 수동 입력 없이 자동 생성

---

## 3. 데이터 모델

### Order

| 필드 | 타입 | 설명 | 제약 |
|------|------|------|------|
| `order_no` | `str` | 주문 번호 (PK) | 자동 생성, 형식: `ORD-YYYYMMDD-XXXX` |
| `sample_id` | `str` | 샘플 ID | 형식: `S-NNN` (예: `S-001`) |
| `customer_name` | `str` | 고객명 | 유니코드(한글) 지원 |
| `quantity` | `int` | 수량 | 0 이상 |
| `status` | `str` | 주문 상태 | 아래 Status 목록 참고 |

### Status

| 값 | 설명 |
|----|------|
| `RESERVED` | 예약됨 |
| `REJECTED` | 거절됨 |
| `PRODUCING` | 생산 중 |
| `CONFIRMED` | 확정됨 |
| `RELEASED` | 출고됨 |

---

## 4. 데이터 생성 규칙

### 4.1 order_no

- 형식: `ORD-{YYYYMMDD}-{XXXX}`
  - `YYYYMMDD`: 생성 실행 날짜
  - `XXXX`: 0000부터 순차 증가하는 4자리 시퀀스 번호
- 매 `generate()` 호출마다 0000부터 다시 시작
- 예시: `ORD-20260508-0000`, `ORD-20260508-0001`

### 4.2 sample_id

- 형식: `S-NNN` (3자리 zero-padding)
- 범위: `S-001` ~ `S-050` 중 랜덤 선택

### 4.3 customer_name

- 한국 이름 풀(pool)에서 랜덤 선택
- 최소 10개 이상의 이름 후보 유지

### 4.4 quantity

- 0 ~ 100 사이 랜덤 정수

### 4.5 status

- `counts` 파라미터에 Status별 생성 수량을 지정하여 결정

---

## 5. DB 연결

### 5.1 스토리지 형식

JSON 파일 기반 저장소를 기본으로 사용.  
Status별로 파일을 분리하여 관리:

```
data/
├── reserved.json
├── rejected.json
├── producing.json
├── confirmed.json
└── released.json
```

각 파일의 구조:

```json
{
  "ORD-20260508-0000": {
    "order_no": "ORD-20260508-0000",
    "sample_id": "S-001",
    "customer_name": "홍길동",
    "quantity": 3,
    "status": "RESERVED"
  }
}
```

### 5.2 초기화 동작

`generate()` 호출 시 DB 전체를 초기화한 뒤 새 데이터를 삽입한다.

- 5개 Status 파일 전체를 빈 상태(`{}`)로 초기화
- 생성된 레코드를 각 Status 파일에 분배하여 삽입
- 파일이 존재하지 않으면 새로 생성

---

## 6. 함수 인터페이스

이 라이브러리의 함수를 직접 호출하여 사용한다.

### 6.1 generate

```python
def generate(
    counts: dict[str, int],
    seed: int | None = None,
) -> list[Order]
```

| 파라미터 | 타입 | 기본값 | 설명 |
|----------|------|--------|------|
| `counts` | `dict[str, int]` | (필수) | Status별 생성할 레코드 수. 5개 Status 키를 모두 포함해야 함 |
| `seed` | `int \| None` | `None` | 랜덤 시드 고정. `None`이면 매번 다름 |

함수 내부에서 DB 초기화 및 삽입을 모두 처리한다. 반환값(`list[Order]`)은 참조용이며, 호출자가 별도로 DB를 제어할 필요 없다.

### 6.2 사용 예시

```python
from dummy_data_generator import generate

orders = generate(counts={
    "RESERVED":  5,
    "REJECTED":  2,
    "PRODUCING": 8,
    "CONFIRMED": 3,
    "RELEASED":  2,
})

# 재현 가능한 데이터 생성
orders = generate(
    counts={
        "RESERVED":  5,
        "REJECTED":  2,
        "PRODUCING": 8,
        "CONFIRMED": 3,
        "RELEASED":  2,
    },
    seed=42,
)
```

---

## 7. 출력

표준 출력 및 로그를 일절 출력하지 않는다. 반환값 `list[Order]`는 참조용으로만 제공되며, DB 제어는 `generate()` 내부에서 완결된다.

---

## 8. 프로젝트 구조

```
DummyDataGenerator/
├── dummy_data_generator/
│   ├── __init__.py       # generate() 함수 노출
│   ├── generator.py      # 더미 데이터 생성 로직
│   ├── db.py             # DB(JSON) 읽기·쓰기
│   └── models.py         # Order 데이터클래스
├── data/                 # 생성된 JSON 파일 저장 위치
│   └── .gitkeep
└── docs/
    └── SPEC.md
```

---

## 9. 기술 스택

- **언어:** Python 3.10+
- **외부 의존성:** 없음 (표준 라이브러리만 사용)
- **인코딩:** UTF-8 (`ensure_ascii=False`)

---

## 10. 제약 및 가정

- `order_no` 시퀀스는 매 `generate()` 호출마다 0000부터 시작하므로 중복 없음
- `data/` 디렉터리가 없으면 자동 생성
- `counts`의 키는 정의된 5개 Status 값과 일치해야 하며, 누락되거나 미정의 키가 있으면 `ValueError` 발생
- `counts`의 각 값은 0 이상의 정수여야 하며, 그 외 값은 `ValueError` 발생
- Status 키는 대소문자를 구분함
