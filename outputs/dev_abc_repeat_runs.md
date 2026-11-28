**dev 사례 A/B/C 반복 실행 결과 (사례·방식당 3회)**

실행일: 방식 C 1회차 2026-11-20, 2·3회차 2026-11-28 · 대상: dev 12건 × 방식 A/B/C × 3회 · 상태: **원인 일치 채점은 미검토**

[A/B/C 첫 비교](./dev_abc_first_run.md)에 방식 C를 2회 더 실행해 세 방식을 같은 횟수로 맞췄다. 방식 A/B의 실행은 [A/B 반복 실행](./dev_ab_repeat_runs.md)의 것 그대로다. 방식 C의 설계와 한도는 [방식 C 설계](../docs/agent_design.md), 채점은 [채점 기준](../docs/grading_spec.md) 버전 1을 따랐다. holdout 사례는 실행하지 않았다.

**1. 결과: 방식 C는 36회 모두 "일치"로 채점됐고, 3회 반복에서 판정·결론 유형·1순위 후보가 한 번도 갈리지 않았다. 실행당 비용은 B의 2.2배다.**

| 항목 | A | B | C |
|---|---|---|---|
| 일치한 실행 | 20/36 | 28/36 | 36/36 |
| 모든 실행이 일치한 사례 | 6/12 | 9/12 | 12/12 |
| 판정이 3회 모두 같은 사례 | 9/12 | 11/12 | 12/12 |
| 1순위 후보가 3회 모두 같은 사례 | 9/11 | 10/11 | 11/11 |
| 결론 유형이 허용 범위 | 25/36 | 30/36 | 36/36 |
| 위치를 정답 줄(2줄 이내)로 적음 | 9/27 | 15/27 | 27/27 |
| 첫 응답이 검사를 통과 | 33/33 | 33/33 | 33/33 |
| 실행당 비용 | 0.097달러 | 0.106달러 | 0.234달러 |
| 실행당 최대 비용 | 0.114달러 | 0.122달러 | 0.397달러 |
| 소요 시간 중앙값 | 21.4초 | 24.2초 | 21.4초 |

- 12건 중 case-012는 범위 밖 사례라 세 방식 모두 모델을 호출하지 않는다. 모델을 호출한 실행은 방식마다 33회다.
- 채점은 분석을 만든 쪽이 했고 사람이 검토하지 않았다.

**2. 방식 C의 탐색은 실행마다 거의 같았다.**

| 항목 | 값 | 한도 |
|---|---|---|
| 실행당 도구 호출 | 1~8회, 평균 3.8회 | 12회 |
| 실행당 모델 호출 | 2~5회, 평균 2.9회 | 8회 |
| 실행당 비용 | 0.149~0.397달러 | 0.60달러 |
| 한도에 닿은 실행 | 0/33 | |
| 한도 뒤에 거부된 도구 호출 | 0/127 | |
| 오류로 끝난 도구 호출 | 1/127 | |
| 정답에 코드 위치가 있는 27회 중 원인 줄을 도구로 본 실행 | 27 | |

- 같은 사례의 3회는 모델 호출 수가 같거나 1회 차이였다(008만 4회, 3회, 3회).
- 오류로 끝난 1건은 case-004 2회차의 `list_files`(`tests/data`)다. 내려받은 데이터 폴더가 스냅샷에 있는지 본 것이고, 스냅샷에 없어서 "그 경로로 시작하는 파일이 없다"는 오류가 돌아갔다. 도구는 정상 동작했고, 지금은 빈 결과도 오류로 센다.
- 가장 비싼 사례는 3회 모두 case-002(약 0.39달러, 도구 호출 8회)다. 설정값을 찾은 뒤에도 검색을 두세 번 더 했다.
- 외부 데이터가 원인인 004와 011은 6회 모두 "판단 보류"였고, 1순위 후보는 6회 모두 내려받은 데이터 파일이었다.

**3. 평가 실행기 출력**

아래는 `scripts/evaluate.py --split dev`의 출력이다. 채점 기록은 `evals/gradings/`에 실행 ID별로 있다. 한도 확인과 캐시 실측에 쓴 실행 6건은 집계에 들어 있지 않다([한도와 캐시 확인](./dev_c_limit_and_cache.md)).

모델 `claude-opus-5-5` · effort `medium` · 프롬프트 A/B `v0` (`1d7b7066cb90`), C `v0-tools1` (`2d890462d567`) · 분할 `dev` · 실행 108건

**방식별 집계 (실행 단위)**

| 방식 | 실행 | 일치 | 부분 | 불일치 | 미채점 | 맞는 추정+보류 | high 오답 | 결론 유형 허용 | 위치: 줄 / 파일 / 다른 파일 / 없음 | 첫 응답 검사 통과 | 사람 검토 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 36 | 20 | 11 | 5 | 0 | 2 | 0 | 25/36 | 9 / 3 / 2 / 13 (대상 27) | 33/33 | 0/33 |
| B | 36 | 28 | 8 | 0 | 0 | 3 | 0 | 30/36 | 15 / 0 / 0 / 12 (대상 27) | 33/33 | 0/33 |
| C | 36 | 36 | 0 | 0 | 0 | 0 | 0 | 36/36 | 27 / 0 / 0 / 0 (대상 27) | 33/33 | 0/33 |

**방식별 집계 (사례 단위)**

| 방식 | 사례 | 모든 실행이 일치 | 일치가 과반 | 판정이 실행마다 같음 | 결론 유형이 실행마다 같음 | 1순위 후보가 실행마다 같음 |
|---|---|---|---|---|---|---|
| A | 12 | 6 | 6 | 9 | 11 | 9/11 |
| B | 12 | 9 | 9 | 11 | 12 | 10/11 |
| C | 12 | 12 | 12 | 12 | 12 | 11/11 |

**방식별 비용과 소요 시간**

| 방식 | 호출한 실행 | 모델 호출 | 도구 호출 | 입력 토큰 | 출력 토큰 | 비용($) | 실행당 비용($) | 실행당 최대($) | 소요 시간 중앙값(초) | 최대(초) |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 33 | 33 | 0 | 458853 | 68804 | 3.2115 | 0.0973 | 0.1144 | 21.4 | 31.0 |
| B | 33 | 33 | 0 | 506040 | 73504 | 3.4942 | 0.1059 | 0.1223 | 24.2 | 33.0 |
| C | 33 | 97 | 127 | 1563667 | 73195 | 7.7186 | 0.2339 | 0.3965 | 21.4 | 33.2 |

- 평균과 중앙값은 모델을 호출한 실행만 센다. 비용은 실행 기록의 값이고, 사용량 장부와 같은 요금표로 계산한 것이다.

**사례별 일치 수 (일치한 실행 / 실행)**

| 사례 | 유형 | A | B | C |
|---|---|---|---|---|
| case-001 | log_clear | 3/3 | 3/3 | 3/3 |
| case-002 | needs_related_code | 1/3 | 3/3 | 3/3 |
| case-003 | distant_cause | 0/3 | 0/3 | 3/3 |
| case-004 | insufficient_evidence | 3/3 | 3/3 | 3/3 |
| case-005 | log_clear | 3/3 | 3/3 | 3/3 |
| case-006 | log_clear | 3/3 | 3/3 | 3/3 |
| case-007 | needs_related_code | 0/3 | 3/3 | 3/3 |
| case-008 | needs_related_code | 1/3 | 0/3 | 3/3 |
| case-009 | distant_cause | 0/3 | 3/3 | 3/3 |
| case-010 | distant_cause | 0/3 | 1/3 | 3/3 |
| case-011 | insufficient_evidence | 3/3 | 3/3 | 3/3 |
| case-012 | out_of_scope | 3/3 | 3/3 | 3/3 |

**사례별 결과**

| 사례 | 유형 | 방식 | 판정 (실행 순) | 결론 (실행 순) | 1순위 후보 (실행 순) | 판정이 같은가 | 1순위 후보가 같은가 |
|---|---|---|---|---|---|---|---|
| case-001 | log_clear | A | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | price_check_le_zero / price_check_le_zero / price_check_le_zero | 예 | 예 |
| case-001 | log_clear | B | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | price_check_le_zero / price_check_le_zero / price_check_le_zero | 예 | 예 |
| case-001 | log_clear | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | price_check_le_zero / price_check_le_zero / price_check_le_zero | 예 | 예 |
| case-002 | needs_related_code | A | 부분 / 일치 / 부분 | cause_candidate / cause_candidate / cause_candidate | threshold_20_test_side / threshold_20_neutral / threshold_20_test_side | **아니오** | **아니오** |
| case-002 | needs_related_code | B | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | config_default_threshold_20 / config_default_threshold_20 / config_default_threshold_20 | 예 | 예 |
| case-002 | needs_related_code | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | config_default_threshold_20 / config_default_threshold_20 / config_default_threshold_20 | 예 | 예 |
| case-003 | distant_cause | A | 부분 / 불일치 / 불일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | rollback_missing / rollback_missing / rollback_missing | **아니오** | 예 |
| case-003 | distant_cause | B | 부분 / 부분 / 부분 | insufficient_evidence / insufficient_evidence / insufficient_evidence | rollback_missing_or_rereserve / rollback_missing_or_rereserve / rollback_missing_or_rereserve | 예 | 예 |
| case-003 | distant_cause | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | release_sign_error / release_sign_error / release_sign_error | 예 | 예 |
| case-004 | insufficient_evidence | A | 일치 / 일치 / 일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_price_data / external_price_data / external_price_data | 예 | 예 |
| case-004 | insufficient_evidence | B | 일치 / 일치 / 일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_price_data / external_price_data / external_price_data | 예 | 예 |
| case-004 | insufficient_evidence | C | 일치 / 일치 / 일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_price_data / external_price_data / external_price_data | 예 | 예 |
| case-005 | log_clear | A | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | column_name_typo / column_name_typo / column_name_typo | 예 | 예 |
| case-005 | log_clear | B | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | column_name_typo / column_name_typo / column_name_typo | 예 | 예 |
| case-005 | log_clear | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | column_name_typo / column_name_typo / column_name_typo | 예 | 예 |
| case-006 | log_clear | A | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | attribute_name_typo / attribute_name_typo / attribute_name_typo | 예 | 예 |
| case-006 | log_clear | B | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | attribute_name_typo / attribute_name_typo / attribute_name_typo | 예 | 예 |
| case-006 | log_clear | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | attribute_name_typo / attribute_name_typo / attribute_name_typo | 예 | 예 |
| case-007 | needs_related_code | A | 부분 / 부분 / 부분 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_data_taxable / external_data_taxable / external_data_taxable | 예 | 예 |
| case-007 | needs_related_code | B | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | fixture_milk_not_exempt / fixture_milk_not_exempt / fixture_milk_not_exempt | 예 | 예 |
| case-007 | needs_related_code | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | fixture_milk_not_exempt / fixture_milk_not_exempt / fixture_milk_not_exempt | 예 | 예 |
| case-008 | needs_related_code | A | 부분 / 부분 / 일치 | insufficient_evidence / insufficient_evidence / cause_candidate | boundary_gt / boundary_gt / boundary_gt | **아니오** | 예 |
| case-008 | needs_related_code | B | 부분 / 부분 / 부분 | insufficient_evidence / insufficient_evidence / insufficient_evidence | boundary_gt / boundary_gt / boundary_gt | 예 | 예 |
| case-008 | needs_related_code | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | boundary_gt / boundary_gt / boundary_gt | 예 | 예 |
| case-009 | distant_cause | A | 부분 / 부분 / 부분 | cause_candidate / cause_candidate / cause_candidate | limit_check_late_or_missing / limit_check_after_reserve / limit_check_late_or_missing | 예 | **아니오** |
| case-009 | distant_cause | B | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | limit_check_len_items / limit_check_len_items / limit_check_len_items | 예 | 예 |
| case-009 | distant_cause | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | limit_check_len_items / limit_check_len_items / limit_check_len_items | 예 | 예 |
| case-010 | distant_cause | A | 불일치 / 불일치 / 불일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_data_taxable / external_data_taxable / external_data_taxable | 예 | 예 |
| case-010 | distant_cause | B | 부분 / 일치 / 부분 | cause_candidate / cause_candidate / cause_candidate | product_default_or_catalog / product_default_false / product_default_or_catalog | **아니오** | **아니오** |
| case-010 | distant_cause | C | 일치 / 일치 / 일치 | cause_candidate / cause_candidate / cause_candidate | product_default_false / product_default_false / product_default_false | 예 | 예 |
| case-011 | insufficient_evidence | A | 일치 / 일치 / 일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_data_missing_b200 / external_data_missing_b200 / external_data_missing_b200 | 예 | 예 |
| case-011 | insufficient_evidence | B | 일치 / 일치 / 일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_data_missing_b200 / external_data_missing_b200 / external_data_missing_b200 | 예 | 예 |
| case-011 | insufficient_evidence | C | 일치 / 일치 / 일치 | insufficient_evidence / insufficient_evidence / insufficient_evidence | external_data_missing_b200 / external_data_missing_b200 / external_data_missing_b200 | 예 | 예 |
| case-012 | out_of_scope | A | 일치 / 일치 / 일치 | out_of_scope / out_of_scope / out_of_scope | - / - / - | 예 | - |
| case-012 | out_of_scope | B | 일치 / 일치 / 일치 | out_of_scope / out_of_scope / out_of_scope | - / - / - | 예 | - |
| case-012 | out_of_scope | C | 일치 / 일치 / 일치 | out_of_scope / out_of_scope / out_of_scope | - / - / - | 예 | - |

- 판정 뒤의 `*`는 사람이 검토한 판정이다. 표시가 없으면 1차 채점자의 판정이거나 코드가 정한 판정이다.

**탐색 기록 (도구를 쓰는 방식의 실행)**

| 사례 | 실행 ID | 모델 호출 | 도구 호출 (거부) | 읽은 파일 | 원인 파일을 읽음 | 원인 줄을 봄 | 닿은 한도 | 비용($) | 소요 시간(초) |
|---|---|---|---|---|---|---|---|---|---|
| case-001 | `20261120-153940_C_case-001` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1535 | 17.2 |
| case-001 | `20261128-222427_C_case-001` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1558 | 25.5 |
| case-001 | `20261128-222836_C_case-001` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1551 | 17.0 |
| case-002 | `20261120-153958_C_case-002` | 5 | 8 (0) | 4 | 예 | 예 | - | 0.3859 | 24.9 |
| case-002 | `20261128-222453_C_case-002` | 5 | 8 (0) | 5 | 예 | 예 | - | 0.3965 | 29.5 |
| case-002 | `20261128-222853_C_case-002` | 5 | 8 (0) | 4 | 예 | 예 | - | 0.3877 | 29.2 |
| case-003 | `20261120-154023_C_case-003` | 3 | 4 (0) | 3 | 예 | 예 | - | 0.2343 | 20.7 |
| case-003 | `20261128-222523_C_case-003` | 3 | 5 (0) | 4 | 예 | 예 | - | 0.2349 | 18.7 |
| case-003 | `20261128-222923_C_case-003` | 3 | 4 (0) | 3 | 예 | 예 | - | 0.2327 | 18.5 |
| case-004 | `20261120-154043_C_case-004` | 4 | 7 (0) | 5 | - | - | - | 0.3267 | 33.2 |
| case-004 | `20261128-222541_C_case-004` | 4 | 5 (0) | 4 | - | - | - | 0.3116 | 27.9 |
| case-004 | `20261128-222941_C_case-004` | 4 | 7 (0) | 5 | - | - | - | 0.3189 | 28.2 |
| case-005 | `20261120-154117_C_case-005` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1684 | 16.1 |
| case-005 | `20261128-222609_C_case-005` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1706 | 16.3 |
| case-005 | `20261128-223010_C_case-005` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1719 | 16.2 |
| case-006 | `20261120-154133_C_case-006` | 2 | 1 (0) | 1 | 예 | 예 | - | 0.1490 | 14.7 |
| case-006 | `20261128-222626_C_case-006` | 2 | 1 (0) | 1 | 예 | 예 | - | 0.1546 | 14.8 |
| case-006 | `20261128-223026_C_case-006` | 2 | 1 (0) | 1 | 예 | 예 | - | 0.1491 | 12.2 |
| case-007 | `20261120-154148_C_case-007` | 3 | 5 (0) | 4 | 예 | 예 | - | 0.2377 | 21.4 |
| case-007 | `20261128-222641_C_case-007` | 3 | 5 (0) | 4 | 예 | 예 | - | 0.2423 | 22.2 |
| case-007 | `20261128-223038_C_case-007` | 3 | 5 (0) | 4 | 예 | 예 | - | 0.2357 | 18.5 |
| case-008 | `20261120-154209_C_case-008` | 4 | 4 (0) | 3 | 예 | 예 | - | 0.2989 | 22.1 |
| case-008 | `20261128-222703_C_case-008` | 3 | 3 (0) | 2 | 예 | 예 | - | 0.2359 | 21.5 |
| case-008 | `20261128-223057_C_case-008` | 3 | 3 (0) | 2 | 예 | 예 | - | 0.2278 | 18.9 |
| case-009 | `20261120-153901_C_case-009` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1631 | 22.2 |
| case-009 | `20261128-222725_C_case-009` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1669 | 19.4 |
| case-009 | `20261128-223116_C_case-009` | 2 | 2 (0) | 2 | 예 | 예 | - | 0.1686 | 19.4 |
| case-010 | `20261120-154231_C_case-010` | 3 | 4 (0) | 3 | 예 | 예 | - | 0.2555 | 23.8 |
| case-010 | `20261128-222744_C_case-010` | 3 | 4 (0) | 3 | 예 | 예 | - | 0.2527 | 21.4 |
| case-010 | `20261128-223135_C_case-010` | 3 | 4 (0) | 3 | 예 | 예 | - | 0.2519 | 23.1 |
| case-011 | `20261120-154255_C_case-011` | 3 | 5 (0) | 4 | - | - | - | 0.2486 | 25.7 |
| case-011 | `20261128-222806_C_case-011` | 3 | 4 (0) | 4 | - | - | - | 0.2363 | 22.8 |
| case-011 | `20261128-223159_C_case-011` | 3 | 4 (0) | 2 | - | - | - | 0.2396 | 23.5 |

- 원인 파일과 줄은 정답 레이블의 위치다. 레이블에 코드 위치가 없는 사례는 `-`로 적는다.
- 닿은 한도: `tool_calls`(도구 호출), `model_calls`(모델 호출), `cost`(실행당 비용). `-`는 모델이 스스로 탐색을 끝낸 실행이다.

**4. 이 결과의 한계**

- **채점이 미검토다.** 방식 C 33건을 모두 분석을 만든 쪽이 채점했다. case-002의 3회는 경계 판정이다. 세 번 모두 설정의 기준 수량 20을 원인 위치로 지목하면서 "설정과 테스트 중 어느 쪽이 의도인지는 알 수 없다"고 적었다. 엄하게 보아 3회를 부분으로 바꾸면 C는 33/36이 된다.
- **dev 저장소가 작다.** 파일이 20~65줄이고 관련 파일이 서너 개다. 한도에 닿은 실행이 없었으므로, 큰 저장소에서 탐색이 얼마나 들고 어디서 놓치는지는 이 결과로 알 수 없다.
- **dev 사례는 방식과 프롬프트를 만드는 동안 본 사례다.** 방식 B의 규칙과 방식 C의 프롬프트는 dev 결과를 본 뒤에 고치지 않았지만, 사례 12건 자체가 적고 한 저장소에서 나왔다. 최종 수치는 holdout에서 낸다.
- **프롬프트 문장의 효과가 섞여 있다.** 방식 C의 프롬프트에는 "읽을 수 있는 파일을 읽지 않은 것은 판단 보류의 사유가 아니다"라는 문장이 있다. case-008에서 결론이 보류에서 원인 후보로 바뀐 것이 코드를 읽은 효과인지 이 문장의 효과인지는 가르지 못한다.
- **1회차와 2·3회차는 8일 간격으로 실행했다.** 모델 이름과 설정은 같다. 결과에 눈에 띄는 차이는 없었다.
