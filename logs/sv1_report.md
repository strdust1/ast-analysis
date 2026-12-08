# Báo cáo tổng hợp phân tích AST tĩnh (SV1)

## 1. Tổng quan toàn bộ batch
- **Số file phân tích:** 11
- **Tổng số evidence:** 346
- **Phân bổ node chính:** `If=33`, `Compare=32`, `Call=274`, `Raise=6`
- **Tổng lời gọi hàm (`Call inventory`):** 274 (có `*args`: 1, có `**kwargs`: 0)

## 2. Bảng thống kê theo từng file
| File | Total Evidences | If | Compare | Call | Raise | *args Calls | **kwargs Calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `samplefiles\sample_1.py` | 5 | 1 | 1 | 3 | 0 | 0 | 0 |
| `samplefiles\sample_2.py` | 2 | 0 | 1 | 1 | 0 | 0 | 0 |
| `samplefiles\sample_3.py` | 2 | 0 | 0 | 2 | 0 | 0 | 0 |
| `samplefiles\sample_sv1.py` | 9 | 2 | 2 | 4 | 1 | 0 | 0 |
| `src\ex01_parse_and_dump.py` | 18 | 2 | 2 | 13 | 1 | 0 | 0 |
| `src\ex02_node_counter.py` | 46 | 3 | 2 | 39 | 1 | 1 | 0 |
| `src\ex03_sv1_visitor.py` | 87 | 7 | 11 | 68 | 1 | 0 | 0 |
| `src\ex04_sv1_report.py` | 38 | 3 | 4 | 30 | 1 | 0 | 0 |
| `src\ex05_sv1_batch_compare.py` | 60 | 7 | 5 | 47 | 1 | 0 | 0 |
| `src\ex06_sv1_query_filter.py` | 75 | 7 | 3 | 65 | 0 | 0 | 0 |
| `src\hello.py` | 4 | 1 | 1 | 2 | 0 | 0 | 0 |

## 3. Các điểm `Raise` ghi nhận được
- `samplefiles\sample_sv1.py` (dòng 3): exc=ValueError('Độ tuổi nhập k hợp lệ') | line: raise ValueError("Độ tuổi nhập k hợp lệ")
- `src\ex01_parse_and_dump.py` (dòng 15): exc=FileNotFoundError(f'Không tìm thấy file nguồn: {target}') | line: raise FileNotFoundError(f"Không tìm thấy file nguồn: {target}")
- `src\ex02_node_counter.py` (dòng 64): exc=FileNotFoundError(f'Không tìm thấy file: {path}') | line: raise FileNotFoundError(f"Không tìm thấy file: {path}")
- `src\ex03_sv1_visitor.py` (dòng 152): exc=FileNotFoundError(f'Không tìm thấy file: {target}') | line: raise FileNotFoundError(f"Không tìm thấy file: {target}")
- `src\ex04_sv1_report.py` (dòng 37): exc=FileNotFoundError(f'Không tìm thấy file: {target}') | line: raise FileNotFoundError(f"Không tìm thấy file: {target}")
- `src\ex05_sv1_batch_compare.py` (dòng 19): exc=FileNotFoundError(f'Không tìm thấy đường dẫn: {p}') | line: raise FileNotFoundError(f"Không tìm thấy đường dẫn: {p}")

## 4. Các lời gọi hàm có `*args` / `**kwargs`
- `src\ex02_node_counter.py` (dòng 38): `max` (*args=True, **kwargs=False)
